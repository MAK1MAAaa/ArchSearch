"""Explicit preparation, local serving, and reproducible offline evaluation."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from archsearch.config import DEFAULT_HOME
from archsearch.corpus import CorpusError, load_corpus
from archsearch.evaluation import EXTRA_METHODS
from archsearch.history import HistoryUnavailable, prepare_history
from archsearch.index import IndexUnavailable, prepare_index


def _report_reuse(reused: int, total: int) -> None:
    if reused == total:
        message = f"本地索引校验通过，复用全部 {total} 条向量。"
    else:
        message = f"复用 {reused} 条向量，正在为 {total - reused} 条资料生成向量。"
    print(message, file=sys.stderr, flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(prog="archsearch", description="古迹语义检索与地图")
    parser.add_argument("--home", type=Path, default=DEFAULT_HOME, help="模型、索引与报告目录")
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="校验并更新本地索引，模型缺失时联网下载")
    prepare.add_argument("--force", action="store_true", help="忽略已有向量，重新编码全部资料")
    commands.add_parser("prepare-history", help="准备固定版本 Cliopatria 历史疆域本地缓存")
    commands.add_parser("coverage", help="离线报告资料来源、国家／地区覆盖及未知状态")
    serve = commands.add_parser("serve", help="启动网页及 API，支持可选的天地图浏览器配置")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.add_argument(
        "--judging-report", help="标注使用 HOME/reports 下的指定报告文件名，默认 evaluation.json",
    )
    serve.add_argument(
        "--judging-queries", type=Path,
        help="标注绑定评测所用的查询文件，默认使用开发题。不同题集请使用独立的 --home",
    )
    evaluate = commands.add_parser("evaluate", help="输出中英查询的排名、耗时及已标注指标")
    evaluate.add_argument(
        "--include", action="append", default=[], choices=EXTRA_METHODS,
        help="在 BM25 和 E5 之外增加指定方法的中英文对照，可重复使用",
    )
    evaluate.add_argument("--from-report", type=Path, help="复用冻结排名和同名候选池，不运行模型")
    evaluate.add_argument("--allow-remote", action="store_true",
                          help="允许指定对话服务接收问题和必要原文摘录")
    evaluate.add_argument("--input-usd-per-million", type=float, help="每百万输入 token 美元单价")
    evaluate.add_argument("--output-usd-per-million", type=float, help="每百万输出 token 美元单价")
    evaluate.add_argument("--qrels", type=Path, help="人工确认的相关性标注 JSON")
    evaluate.add_argument("--queries", type=Path, help="20或40对双语查询文件，默认使用原20对开发题")
    evaluate.add_argument(
        "--expansions", type=Path,
        help="用本地冻结译文对 BM25、E5、Hybrid 分别运行原查询和跨语言扩展对照",
    )
    evaluate.add_argument(
        "--zh-rerank-ablation", action="store_true",
        help="配合 --expansions，对比 Hybrid 仅扩展中文查询与 Cross-Encoder 重排的独立及叠加效果",
    )
    evaluate.add_argument(
        "--v4-ablation", action="store_true",
        help="配合 --expansions，在 Hybrid 和 V3 基线上比较强制拆解与自适应检索",
    )
    evaluate.add_argument(
        "--v5-ablation", action="store_true",
        help="配合 --expansions，在 V4 对照上增加联合约束、单轮和多轮证据核验",
    )
    evaluate.add_argument(
        "--output", type=Path, help="报告 JSON 文件，默认 HOME/reports/evaluation.json"
    )
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            print("正在校验本地语料、模型和索引…", file=sys.stderr, flush=True)
            result = prepare_index(
                load_corpus(), args.home, force=args.force, progress=_report_reuse,
            )
            print(json.dumps({"ready": True, "count": len(result["site_ids"])}, ensure_ascii=False))
        elif args.command == "prepare-history":
            print(json.dumps(prepare_history(args.home), ensure_ascii=False, indent=2))
        elif args.command == "coverage":
            from archsearch.corpus import CORPUS_VERSION
            from archsearch.coverage import CatalogueIndex

            coverage = CatalogueIndex(load_corpus(), CORPUS_VERSION).coverage()
            print(coverage.model_dump_json(indent=2))
        elif args.command == "serve":
            os.environ["HF_HUB_OFFLINE"] = "1"
            import uvicorn

            from archsearch.api import create_app
            from archsearch.env_config import (
                EnvConfigError,
                load_env_config,
                load_modern_map_env_config,
            )
            from archsearch.judging import validate_report_name
            from archsearch.llm import LlmManager

            if args.judging_report is not None:
                validate_report_name(args.judging_report)
            env_path = Path.cwd() / ".env"
            try:
                config = load_env_config(env_path)
            except EnvConfigError as error:
                print(f"ArchSearch: {error} 基础检索和地图继续启动。", file=sys.stderr)
                llm = LlmManager(environment_config_invalid=True)
            else:
                llm = LlmManager.from_environment(config)
            print("正在加载本地语料和检索索引…", file=sys.stderr, flush=True)
            modern_map = load_modern_map_env_config(env_path)
            if args.judging_report is None and args.judging_queries is None:
                app = create_app(args.home, llm=llm, modern_map=modern_map)
            else:
                app = create_app(
                    args.home, llm=llm, modern_map=modern_map,
                    judging_report=args.judging_report or "evaluation.json",
                    judging_queries=args.judging_queries,
                )
            uvicorn.run(app, host=args.host, port=args.port)
        else:
            from archsearch.evaluation import evaluate_corpus, rescore_report
            from archsearch.experiments import DIALOG_METHODS, Dialogue, TokenPrices

            prices = None
            if args.input_usd_per_million is not None or args.output_usd_per_million is not None:
                if args.input_usd_per_million is None or args.output_usd_per_million is None:
                    raise ValueError("输入和输出 token 单价必须同时提供。")
                prices = TokenPrices(args.input_usd_per_million, args.output_usd_per_million)
            if args.from_report is not None:
                if args.qrels is None or args.output is None:
                    raise ValueError("--from-report 须同时指定 --qrels 和 --output 新文件。")
                if (args.include or args.expansions or args.zh_rerank_ablation or args.v4_ablation
                        or args.v5_ablation or args.allow_remote or prices):
                    raise ValueError("离线复算不得增加检索方法、模型授权或单价。")
                report = rescore_report(args.from_report, args.qrels, args.output, args.queries)
            else:
                dialogue = None
                dialogue_ablation = args.v4_ablation or args.v5_ablation
                if dialogue_ablation and not args.expansions:
                    option = "--v5-ablation" if args.v5_ablation else "--v4-ablation"
                    raise ValueError(f"{option} 须同时指定 --expansions 冻结译文。")
                if dialogue_ablation or DIALOG_METHODS.intersection(args.include):
                    from archsearch.env_config import load_env_config
                    from archsearch.llm import LlmManager

                    manager = LlmManager.from_environment(load_env_config(Path.cwd() / ".env"))
                    snapshot = manager.snapshot(manager.public_config().revision)
                    dialogue = Dialogue(manager, snapshot, args.allow_remote, prices)
                elif args.allow_remote or prices:
                    raise ValueError("只有对话实验可以指定模型授权或 token 单价。")
                output = args.output or args.home / "reports" / "evaluation.json"
                if args.include or args.expansions or args.zh_rerank_ablation:
                    report = evaluate_corpus(
                        args.home, output, args.qrels, queries=args.queries,
                        include=args.include, dialogue=dialogue, expansions=args.expansions,
                        zh_rerank_ablation=args.zh_rerank_ablation, v4_ablation=args.v4_ablation,
                        v5_ablation=args.v5_ablation,
                    )
                else:
                    report = evaluate_corpus(args.home, output, args.qrels, queries=args.queries)
            print(json.dumps(report, ensure_ascii=False, indent=2))
    except (CorpusError, IndexUnavailable, HistoryUnavailable, ValueError, OSError) as error:
        print(f"ArchSearch: {error}", file=sys.stderr)
        raise SystemExit(1) from error
