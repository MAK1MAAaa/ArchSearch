"""Explicit preparation, local serving, and reproducible offline evaluation."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from archsearch.config import DEFAULT_HOME
from archsearch.corpus import CorpusError, load_corpus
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
    evaluate = commands.add_parser("evaluate", help="输出中英查询的排名、耗时及已标注指标")
    evaluate.add_argument("--qrels", type=Path, help="人工确认的相关性标注 JSON")
    evaluate.add_argument("--queries", type=Path, help="20对双语查询文件，默认保留原研究问题")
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
            from archsearch.llm import LlmManager

            env_path = Path.cwd() / ".env"
            try:
                config = load_env_config(env_path)
            except EnvConfigError as error:
                print(f"ArchSearch: {error} 基础检索和地图继续启动。", file=sys.stderr)
                llm = LlmManager(environment_config_invalid=True)
            else:
                llm = LlmManager.from_environment(config)
            print("正在加载本地语料和检索索引…", file=sys.stderr, flush=True)
            app = create_app(args.home, llm=llm, modern_map=load_modern_map_env_config(env_path))
            uvicorn.run(app, host=args.host, port=args.port)
        else:
            from archsearch.evaluation import evaluate_corpus

            report = evaluate_corpus(
                args.home, args.output or args.home / "reports" / "evaluation.json",
                args.qrels, queries=args.queries,
            )
            print(json.dumps(report, ensure_ascii=False, indent=2))
    except (CorpusError, IndexUnavailable, HistoryUnavailable, ValueError, OSError) as error:
        print(f"ArchSearch: {error}", file=sys.stderr)
        raise SystemExit(1) from error
