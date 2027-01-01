# ArchSearch 五阶段实验指南

先运行原始 20 对开发题，逐项核对中英文意图和相关性。每批原始报告、同名候选池、人工判断及模型文件均留在本机。网页和命令行共用 [Experiments](../src/archsearch/experiments.py)。

## 工作台选哪种方法

普通检索沿用本地 E5 和可选的查询增强。智能研究直接使用 Agentic RAG。实验模式每次运行下表中的一种方法，保留问题和筛选，不叠加普通检索的改写。

| 阶段 | 方法 | 执行方式 |
| --- | --- | --- |
| V1 | `bm25`、`semantic` | 分别对原始问题做词项匹配和 E5 语义检索 |
| V2 | `hybrid` | 同一筛选范围内，按 `1 / (60 + 名次)` 累加两路排名，BM25 零分不投票，同分按资料 ID 排列 |
| V3 | `rerank` | 用本地 Cross-Encoder 对 Hybrid 前 50 条重新排序，同分保留融合顺序 |
| V4 | `decompose`、`adaptive` | 强制规划或按问题结构决定是否规划。保留原查询，最多再加 2 条子查询，各取前 50 条按名次融合 |
| V5 | `agentic` | 首轮查询保持完整，按证据缺口补查，固定最终排名后生成回答并逐句核对出处 |

工作台的 V4 和 V5 都以 Hybrid 为基础。命令行的 V4、V5 消融还提供接入 V3 的对照。各种方法的原始分值量纲不同，按名次和同一份人工判断比较。

### 核对一个具体地名

例如在智能研究中输入“马约特「Tsingoni」的清真寺和宣礼塔分别登记了哪些范围？”。英文双引号、弯双引号和直角引号可以指定要查的原文词组。首轮只检索完整问题。只有标题或待核验摘录中出现指定词组的资料可以作为回答证据。多词组时每份证据至少命中其中一个，仍缺证据的词组会记录在缺口中。证据限制只作用于回答，候选列表保留可供核对的其他资料。

可对照[清真寺主体登记 PA97600002](../src/archsearch/data/merimee_extension_manifest.json#L2874)与[宣礼塔登记 PA97600007](../src/archsearch/data/merimee_extension_manifest.json#L4132)。第一条提到宣礼塔是为了明确排除它，判断宣礼塔自身的范围需要第二条。这个例子来自开发诊断题 `mx13`，不计入独立测试。

本地小模型试跑曾在只给出中文译名时混入其他地点，也可能直接返回法文摘录或只覆盖一部分证据。使用原文词组可以缩小证据范围，但可能漏掉仅有其他译名的资料。点击回答中的编号核实原文，再判断陈述与问题是否相符。

## 准备本地模型

1. 按 [README](../README.md) 安装锁定依赖并运行 `uv run --no-sync archsearch prepare`。BM25 可以独立工作。
2. 仅 V3 需要单分数的多语种 Cross-Encoder。下例将[公开模型的固定版本](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1/tree/1427fd652930e4ba29e8149678df786c240d8825)下载到默认数据目录。若已有其他模型，请使用独立目录避免混合文件。

```sh
uv run --no-sync hf download cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 --revision 1427fd652930e4ba29e8149678df786c240d8825 --local-dir .archsearch/reranker config.json model.safetensors tokenizer.json tokenizer_config.json special_tokens_map.json sentencepiece.bpe.model
```

3. V4 和 V5 使用[已配置的对话服务](llm-search.md)，支持原生 Ollama 或 OpenAI 兼容协议。工作台可使用会话配置，批量评测从项目的环境变量和 `.env` 读取。对话模型须能按要求输出 JSON。原生 Ollama 按规划、核验、生成分别使用[结构化输出](https://docs.ollama.com/capabilities/structured-outputs)，OpenAI 兼容服务使用 JSON 对象格式。两条路径都校验返回字段。运行期和 CI 不下载重排模型。

`archsearch --home <目录>` 可更改数据目录，须位于子命令之前。重排在 CPU 上执行，记录模型目录的内容指纹，更换模型后重启服务。

## 从 V1 开始逐步补标

在仓库根目录运行。已有需要保留的同名输出时请另选文件名。服务在前台运行，按 Ctrl+C 停止。

```sh
uv run --no-sync archsearch evaluate
uv run --no-sync archsearch serve
```

打开[本地标注台](http://127.0.0.1:8000/judging)，按[盲标规则](system-guide.md#工作台盲标)核对每条资料，保存原文依据和相关等级。两种语言与不同方法命中的同一资料，在同一意图下仅判断一次。确认后将 V1 结果另存。

```sh
uv run --no-sync archsearch evaluate --from-report .archsearch/reports/evaluation.json --qrels .archsearch/reports/qrels.reviewed.json --output .archsearch/reports/baseline.reviewed.json
```

扩展到 V2 和 V3 时，仍会同时运行四组基线。下例使用两个独立文件名，最后一条命令打开 V3 并集。

```sh
uv run --no-sync archsearch evaluate --include hybrid --output .archsearch/reports/hybrid.json
uv run --no-sync archsearch evaluate --include hybrid --include rerank --output .archsearch/reports/rerank.json
uv run --no-sync archsearch serve --judging-report rerank.json
```

标注台读取 `HOME/reports` 下由启动参数指定的原始报告和同名 `.pool.json`，默认绑定 20 对开发题。使用 40 对[独立测试题](#独立测试集)时，传入 `--judging-queries` 并指定独立的 `--home`。同语料和同题本的批次可共用 `qrels.reviewed.json`，新增候选需要补标并再次确认。若想在同一候选池比较所有方法，请对最后一批的全部排名统一计分。

## 跨语言消融

V2 使用相同的问题、语料和筛选条件，对 BM25、E5、Hybrid 分别运行原查询与跨语言扩展，共 6 个方法组、12 个语言组、240 次检索。仅指定 `--expansions` 即包含原始 Hybrid，无须再加 `--include hybrid`。

先将每个原查询单独翻译成另一种语言。翻译时只提供该条原查询，避免泄露另一半配对题、目标资料、排名或标注。在检索前冻结译文，所有方法共用同一份文件。保留专名和约束，记录模型或译者来源。JSON 文件包含以下字段。

| 字段 | 内容 |
| --- | --- |
| `query_contract_sha256` | 对应 V1 报告的同名字段，绑定原始双语问题和筛选条件 |
| `generator` | 译文生成来源，例如模型标识 |
| `queries` | 每个问题 ID 一条，共 20 条，顺序任意。单条示例为 `{"id":"q01","zh_to_en":"ancient harbor archaeological sites","en_to_zh":"查找古代港口遗址"}` |

将译文文件放在本机，按实际路径运行。示例假设已有 V1 的标注文件。

```sh
uv run --no-sync archsearch evaluate --expansions .archsearch/reports/bm25-e5-ai-v2/expansions.json --qrels .archsearch/reports/qrels.reviewed.json --output .archsearch/reports/v2.json
uv run --no-sync archsearch serve --judging-report v2.json
```

原查询与译文分别检索。单通道扩展组 `bm25_xlang` 和 `semantic_xlang` 各融合两份排名。`hybrid_xlang` 把两种语言各自的 BM25 和 E5 排名一次性融合。每路按筛选后从 1 开始的完整名次累计 `1 / (60 + 名次)`，BM25 零分不参与。总分相同时按资料 ID 排序，最后截取前十。译文只参与检索，不写入语料或判断依据。

报告的 `experiment_config.expansions` 包含冻结输入，逐条译文见扩展组的 `experiment.translation`。两者都纳入运行指纹。离线复算只需要报告、同名候选池及对应标注，不再传 `--expansions`。检索延迟和外部费用不含离线翻译与标注开销。

合并所有组的前十并按问题 ID 和资料 ID 去重，只补判新增项。扩大候选池可能改变 Recall 的分母和 nDCG 的理想排序，应使用相同的并集标注重新计算原查询基线，再与扩展组比较。AI 预标单独保留未确认状态，人工确认前正式指标为 `null`。

## 中文扩展与重排消融

V3 使用 V2 的同一份双向译文和本地 Cross-Encoder。下例保留 V2 六种方法，增加三种方法，合计 18 个语言组、360 次检索，其中 80 次包含重排。每种方法分别运行 20 个中文问题和 20 个英文问题。

```sh
uv run --no-sync archsearch evaluate --expansions .archsearch/reports/bm25-e5-ai-v2/expansions.json --zh-rerank-ablation --qrels .archsearch/reports/qrels.reviewed.json --output .archsearch/reports/v3.json
uv run --no-sync archsearch serve --judging-report v3.json
```

| 主要对照 | 中文问题的召回方式 | 英文问题的召回方式 | 重排 |
| --- | --- | --- | --- |
| `hybrid` | 原查询 | 原查询 | 关闭 |
| `hybrid_zh_only` | 原查询与英文译文 | 原查询 | 关闭 |
| `rerank` | 原查询 | 原查询 | 开启 |
| `rerank_zh_only` | 原查询与英文译文 | 原查询 | 开启 |

仅中文扩展由查询文件的语言字段决定。原查询用 BM25 和 E5 双路融合，加入译文后用四路融合。两种重排都从融合结果中取前 50 条，用**原查询**与每条资料的索引文本组成输入对，按模型相关性分数降序取前十，同分沿用融合次序。译文只改变召回。

评测会核对三组应当相同的排名。英文输入在同一重排设置下须与未扩展组一致。中文仅扩展、不重排时须与 V2 的 `hybrid_xlang` 中文组一致。模型加载失败或对照排名不一致时，报告保留诊断信息，正式指标保持 `null`。

对照 V2 时，先核对原有各组前十和译文是否一致。补齐并集后，在同一批判断上比较 `rerank_zh_only` 与 `hybrid_zh_only`，得到仅中文扩展条件下的重排增量。再与 `rerank` 比较，得到有重排时扩展的增量。分别查看中文、英文及合并结果。报告单列模型指纹与预热时间，逐题延迟包含召回和重排。离线复算按原始报告读取分组与译文，无须传入消融开关。

## V4 路由消融

自适应检索用[本地规则](../src/archsearch/routing.py)检查原问题，无需向模型询问是否拆解。路由不读取题号、标注、候选排名或配对译文。

| `route_reason` | 行为 |
| --- | --- |
| `single_intent` | 单目标查找直接检索，规划耗时及请求数为零。长地名、年代和地域限定本身不触发拆解 |
| `comparison`、`multiple_parts` | 比较、并列要求或多个问题共用一次规划，按不同侧面检索，要求保留共同限定 |
| `alias` | 请求分别检索同一地点的完整名称和别名 |
| `forced` | 强制组始终规划。单目标请求提取一个聚焦短语，多目标与自适应组使用相同的提示 |

每次规划都保留原查询。对模型返回的检索词做格式检查和规范化去重，继承原筛选条件。自适应组没有可用的新词时保留直接检索结果，已发出的请求照常计费。强制组没有可用的新词时标记失败。模型错误、取消及超时继续保留诊断。显式结构规则可能误判未加引号的复合专名，或漏掉省略连接词的多重意图。可用引号保护含连词的专名。

仅测普通 Hybrid 时可运行 `evaluate --include hybrid --include decompose --include adaptive`。下例同时启用 V3 对照，需要本地重排模型、冻结译文及对话服务配置。指定远程服务时仍须显式授权。默认 20 对开发题共 13 种方法、26 个语言组、520 条排名。包含 4 个规划方法组，单次完整运行最多有 160 次规划，重试另计。

```sh
uv run --no-sync archsearch evaluate --v4-ablation --expansions .archsearch/reports/bm25-e5-ai-v3/expansions.json --qrels .archsearch/reports/qrels.reviewed.json --output .archsearch/reports/v4.json
uv run --no-sync archsearch serve --judging-report v4.json
```

| 召回与排序 | 直接检索 | 强制规划 | 自适应规划 |
| --- | --- | --- | --- |
| 普通 Hybrid | `hybrid` | `decompose` | `adaptive` |
| 仅中文扩展 + 重排 | `rerank_zh_only` | `decompose_v3` | `adaptive_v3` |

第二行只给中文原查询加入冻结的英文译文。每条子查询单独走 Hybrid，不套用原查询的译文。先合并各路前 50 名，再用原问题对融合后的前 50 条做一次 Cross-Encoder 重排，最后取前十。第一行省略译文和重排。保留 V3 的其余方法以重建原候选池。

报告记录 `experiment_config.v4_routing`、每组的 `route_reasons` 和 `stop_reasons`。逐题检查 `experiment.calls` 与 `rounds[0].queries` 可区分未调用模型、已规划但没有新词、实际使用子查询三种情况。生成和复算时核对路由及调用次数，并在存在参照组时校验直接检索的排名。旧版只靠模型判断的报告仍可离线读取。比较前先补齐新增配对，统一复算各组。请同时报告按语言分组的检索质量、调用次数、中位耗时和 P95。

## V5 检索与问答消融

使用与 V4 相同的语料、配对查询、冻结译文、本地 E5 和 Cross-Encoder，并配置对话服务。以下命令在原有 13 种方法上增加 3 种，共 16 种方法、32 个语言组。默认开发集每次完整运行产生 640 条排名。标注文件可先使用上一版的未确认判断，补齐新增候选后按同一份标注离线复算。

```sh
uv run --no-sync archsearch evaluate --v5-ablation --expansions .archsearch/reports/bm25-e5-ai-v4/expansions.json --qrels .archsearch/reports/qrels.reviewed.json --output .archsearch/reports/v5.json
uv run --no-sync archsearch serve --judging-report v5.json
uv run --no-sync python -m archsearch.answer_review .archsearch/reports/v5.json --output .archsearch/reports/v5.answers.template.json
```

| 组别 | 查询与排名 | 回答 |
|---|---|---|
| `rerank_zh_only` | V3 仅对中文原问题补充英文译文，再重排前 50 条 | 无 |
| `adaptive_v3` | V4 在检索前决定是否拆解，对各路融合的前 50 条做一次重排 | 无 |
| `joint_v3` | 复用 V4 路由和规划提示，每个侧面随原问题一起检索，保留首轮候选 | 无 |
| `agentic_single` | 与 V3 的首轮排名一致，记录缺口后停止检索 | 核验原文、生成、逐句复核 |
| `agentic` | 首轮与 V3 相同，有缺口时最多补查两轮 | 同一套核验和生成流程 |

### 从检索到引用

1. 在这三组新增对照中，初始候选和分数均来自 V3。每个补充检索词跟在完整原问题之后，沿用原筛选，不复用英文译文。每次从 Hybrid 前 50 名中取至多 10 个未见候选，用原问题评分后与原候选按分数合并，平分保留原有顺序。这样可以避免单个侧面在重排之前挤走首轮候选。工作台和单独的 `--include agentic` 使用普通 Hybrid 和 RRF，无需冻结译文和重排模型。
2. 问答组按排名选取原文。显式并列条件在同一条资料的标题和摘录内检查，优先使用原问题，中文评测遇到非中文原文时可用冻结译文核对。英文并列短语还要检查相邻实词的顺序，避免把路名和警署拼成驿站。别名查询要求出现至少一个完整名称。比较和“或”这类查询交给模型判断。词项检查可漏掉同义表达或误判专名，跨文字系统缺少可比词项时也不能证明语义一致。模型只核验通过初筛的证据，返回支持编号、缺口和可选的追查词。
3. 证据充分时直接结束检索。有缺口时优先使用缺失词项或模型建议，必要时用短缺口补查。重复、超长、没有有效补查词、没有新证据或达到预算时停止。报告的 `rounds` 保留各轮实际查询、摘录来源、决策、截至该轮通过核验的 `verified_ids` 和缺口。某轮可在本地排除所有摘录而没有模型调用。
4. 只把通过核验的证据交给模型回答。逐句复核时每条陈述仅带自己的引文。程序据本地证据编号绑定原文与链接，拒绝未知编号和模型提供的网址。省略未通过核验的陈述和只复述查询的片段，精确匹配的资料标题可保留。全部被拒绝时不显示回答。两次模型判断可能犯同样的错误，仍须独立人工核验。回答率、可追溯引用数量和人工支持率应分开报告。

## 完整实验与成本

以下命令要求本机对话服务和已准备的重排模型。若只测 V4 或 V5，可以省略不需要的 `--include` 项。当前 20 对开发题共 40 条输入。一次包含三种对话方法的全量运行最多发出 600 次实际请求。

```sh
uv run --no-sync archsearch evaluate --include hybrid --include rerank --include decompose --include adaptive --include agentic --output .archsearch/reports/full.json
uv run --no-sync archsearch serve --judging-report full.json
```

每种对话方法对每条输入共用 90 秒、5 次请求的预算，包括换密钥重试。V5 最多 3 轮，每轮最多新增 4 份连续原文摘录，每份至多 320 字符。核验阶段预留生成请求，补查前检查是否还可完成生成及逐句复核。重试耗尽额度而无法复核时记录错误并禁止输出未经核验的陈述。预算耗尽或取消后停止后续调用，已发出的请求可能仍会产生费用。没有充分依据时保留缺口和已有候选。模型、索引或格式错误单列，未完整运行的报告不能发布正式指标。

默认只允许回环地址。批量使用指定的远程模型必须明确添加 `--allow-remote`，可同时指定 `--input-usd-per-million` 和 `--output-usd-per-million`，值为该模型每百万输入、输出 token 的美元单价。只向所选模型发送问题、必要的检索词、证据编号、标题和原文摘录。本地失败不会自动切换到云端。云端缺价格或用量时金额为 `null`。本地外部 API 费用为 0，未计硬件和电费。

每个 `runs.<方法>_<语言>.queries` 条目保留实际排名和检索耗时。对话方法的 `experiment.calls` 记录每次请求的阶段、时长、用量和费用。`comparison` 中的检索 P95 和平均 API 费覆盖生成前的规划、检索、核验和补查。`agentic_single` 和 `agentic` 额外报告含生成及逐句复核的 `end_to_end_p95_ms` 和 `total_api_cost_per_query_usd`。P95 用升序第 `ceil(0.95 × 样本数)` 个观测值。计时不包含批量评测单列的本地检索模型预热。

## 冻结排名与回答核验

用运行时的原始报告和相邻的同名候选池做离线复算。`--from-report` 不执行检索或对话，只写新文件。复算输出没有新候选池，不能代替原报告作为标注入口。以下步骤中的 `full.json` 指同一次完整运行。核验模板可在相关性标注完成前准备。

```sh
uv run --no-sync archsearch evaluate --from-report .archsearch/reports/full.json --qrels .archsearch/reports/qrels.reviewed.json --output .archsearch/reports/full.scored.json
uv run --no-sync python -m archsearch.answer_review .archsearch/reports/full.json --output .archsearch/reports/answers.template.json
```

复制模板为 `answers.reviewed.json`。逐题判断语料是否可回答（`answerable`），写明判断依据（`reason`），按每条陈述的引用原文填写 `claims[].supported`。在 `required_evidence` 逐项填写必要事实及出处 `item` 和有据覆盖情况 `covered`。无答案时不能记为已覆盖。填入核验人 `assessor`，复核后设置 `confirmed=true`。保留原有证据、回答和运行指纹。

```sh
uv run --no-sync python -m archsearch.answer_review .archsearch/reports/full.scored.json --review .archsearch/reports/answers.reviewed.json --output .archsearch/reports/answers.summary.json
```

程序校验引用编号和原始摘录的对应关系。陈述是否真的得到原文支持由人工判断。相关性和回答核验均通过后，分别报告中英文陈述支持率、必要证据覆盖率、正确和错误拒答率、无依据回答率，以及分子、分母和失败案例。无有效分母时保留 `null`。

## 独立测试集

首次复测、开发集 AI 复核后的重跑和失败处理见[泛化实验记录](heldout-study.md)。

[独立题本 v1](../benchmarks/heldout-v1/README.md) 将两套各 20 对的测试题放入同一份文件。每套含专名与别名、主题与地域、多条件与跨资料取证、证据不足各 5 对。测试意图与开发题和历史诊断题分离，语料共享。首次查看排名前已冻结问题、证据判据、检索参数和跨语言译文。开发集人工确认尚未完成，AI 预标仅供探索。

用 `pnpm benchmark:check` 校验冻结输入和检索源码，另用 `uv run --no-sync pytest tests/test_heldout_inputs.py` 重算双语查询契约、检查分层和历史重合。对话服务的标签可能指向不同模型，精确复现须另外比对本机 Ollama 清单与 [parameters.json](../benchmarks/heldout-v1/parameters.json) 的 `dialogue_manifest_sha256`。

在已准备好 E5、重排模型和本地对话服务的仓库根目录依次运行以下命令。两次评测共享默认模型目录，输出分别进入独立目录。示例路径供新运行使用，需要保留历史报告时请更换目录。

```sh
uv run --no-sync archsearch evaluate --v5-ablation --expansions benchmarks/heldout-v1/development-expansions.json --output .archsearch/replication/dev/reports/run.json
uv run --no-sync archsearch evaluate --v5-ablation --queries benchmarks/heldout-v1/queries.json --expansions benchmarks/heldout-v1/expansions.json --output .archsearch/replication/test/reports/run.json
pnpm benchmark:check .archsearch/replication/dev/reports/run.json .archsearch/replication/test/reports/run.json
```

校验会逐组比对 1,920 条输入、译文、语料和模型配置。题本错配、参数变化或运行不完整会返回非零退出码。失败记录须保留，不能替换错误行、改写运行指纹或拿不完整的报告做正式复算。需要提前启动盲标时，可另跑一次不带对话模型的基线并使用对应报告，其他方法的同题资料可通过匹配题本的标注文件保留。

完整报告通过校验后，启动标注台。

```sh
uv run --no-sync archsearch --home .archsearch/replication/test serve --judging-report run.json --judging-queries benchmarks/heldout-v1/queries.json
```

这里使用的专用目录仅用于[测试标注台](http://127.0.0.1:8000/judging)，无需复制索引。开发集标注改用 `--home .archsearch/replication/dev` 并去掉 `--judging-queries`。服务一次绑定一个题本，不能用同一份 `qrels.reviewed.json` 混记两套题。保留每题同资料的一次判断，检查全部前十名及额外取证材料。复算时传入匹配的题本。

```sh
uv run --no-sync archsearch evaluate --from-report .archsearch/replication/test/reports/run.json --queries benchmarks/heldout-v1/queries.json --qrels .archsearch/replication/test/reports/qrels.reviewed.json --output .archsearch/replication/test/reports/rescored.json
```

按语言和有效意图数汇总，保留无已判相关项的题数。Recall@5 的分母是池内已判相关资料。没有相关资料的题目，其 Recall 和 nDCG 保留 `null`。证据是否够回答须另行核验，不能把空池直接计为正确拒答。

## 工作台接口

`POST /api/experiments` 接受同源 JSON。`search` 沿用普通查询的筛选条件，BM25 的 `mode` 为 `bm25`，其余方法为 `semantic`。实验不接受叠加普通查询增强。

```json
{"method":"hybrid","search":{"query":"寻找古代港口遗址","mode":"semantic","limit":10}}
```

对话方法另传当前配置的 `llm_revision`。工作台仅在用户主动确认远程调用后附加 `allow_remote=true` 与 `remote_target`，后者包含已确认的 `provider`、`base_url`、`model`。目标或版本已变时需重新确认。实验分享链接只恢复条件，不能自动触发模型调用。
