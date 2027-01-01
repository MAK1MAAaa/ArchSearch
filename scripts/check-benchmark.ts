/** Check the held-out protocol before running, then check both reports before comparison. */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';

const base = 'benchmarks/heldout-v1/';
const json = (path: string) => JSON.parse(readFileSync(path, 'utf8'));
const digest = (text: string | Buffer) => createHash('sha256').update(text).digest('hex');
const freeze = json(base + 'freeze.json');
const parameters = json(base + 'parameters.json');

function checkFiles(files: Record<string, string>, prefix = '') {
  for (const [file, expected] of Object.entries(files)) {
    assert.equal(digest(readFileSync(prefix + file)), expected, `文件与冻结版本不同 ${file}`);
  }
}

// The two frozen contracts use flat keys, scalars and lists of document IDs.
function contract(value: Record<string, unknown>) {
  return digest(JSON.stringify(value, Object.keys(value).sort()));
}

type Pair = { id: string; query_zh: string; query_en: string; topic: string };
type Split = 'dev' | 'test';

function checkSplit(split: Split, reportPath?: string) {
  const test = split === 'test';
  const path = test ? base + 'queries.json' : 'src/archsearch/data/queries.json';
  const pairs: Pair[] = json(path).queries;
  const translations = json(base + (test ? 'expansions.json' : 'development-expansions.json'));
  const hash = freeze[split + '_query_contract'];
  assert.equal(pairs.length, test ? 40 : 20);
  assert.equal(translations.query_contract_sha256, hash);
  assert.equal(translations.generator, parameters.translation_generator);
  assert.deepEqual(translations.queries.map((row: Pair) => row.id), pairs.map(row => row.id));
  if (!reportPath) return;

  const report = json(reportPath);
  assert.ok(report.semantic_ready === true && !report.warmup_error, `${split} 语义索引不可用`);
  assert.equal(report.query_contract_sha256, hash, `${split} 报告题本不匹配`);
  assert.ok(isDeepStrictEqual(report.queries, pairs), `${split} 报告题目已改变`);
  const { expansions, rerank_warmup_ms, rerank_warmup_error, ...settings } = report.experiment_config;
  assert.ok(Number.isFinite(rerank_warmup_ms) && !rerank_warmup_error, '重排预热失败');
  assert.ok(isDeepStrictEqual(expansions, translations), `${split} 译文不匹配`);
  assert.deepEqual(settings, parameters.method_settings);
  for (const [field, expected] of Object.entries(parameters.benchmark)) {
    const actual = field.endsWith('_contract_sha256')
      ? contract(report[field.slice(0, -'_sha256'.length)]) : report[field];
    assert.equal(actual, expected, `${split} 配置不匹配 ${field}`);
  }
  const methods: string[] = parameters.method_settings.methods;
  assert.equal(Object.keys(report.runs).length, methods.length * 2);
  let failures = 0;
  for (const method of methods) {
    for (const language of ['zh', 'en'] as const) {
      const key = method + '_' + language;
      const run = report.runs[key];
      assert.ok(run?.mode === method && run.language === language, key);
      assert.equal(run.queries.length, pairs.length, key);
      const failed: string[] = [];
      pairs.forEach((pair, index) => {
        const row = run.queries[index];
        assert.ok(row.query_id === pair.id && row.query === pair[`query_${language}`],
          `${key} 记录不匹配 ${pair.id}`);
        if (row.error !== null) failed.push(pair.id);
        else assert.ok(Number.isFinite(row.elapsed_ms) && row.elapsed_ms >= 0, key);
      });
      assert.equal(failed.length, run.failed_queries, key);
      failures += failed.length;
      if (failed.length) console.error(`${key} 失败题号 ${failed.join(' ')}`);
    }
  }
  console.log(`${split} 已核对 ${methods.length * 2 * pairs.length} 条运行记录`);
  if (failures || report.runs_complete !== true) {
    assert.ok(report.metrics === null && report.comparison === null, '未完整运行却发布了指标');
    console.error(`${split} 运行不完整，${failures} 条失败，不能用于正式评分`);
    process.exitCode = 1;
  }
}

const args = process.argv.slice(2);
assert.ok(args.length === 0 || args.length === 2,
  '用法 pnpm benchmark:check [开发集报告.json 测试集报告.json]');
checkFiles(freeze.files_sha256, base);
checkFiles(parameters.retrieval_sources);
checkSplit('dev', args[0]);
checkSplit('test', args[1]);
console.log('独立题本 v1 的冻结输入和检索源码校验通过');
