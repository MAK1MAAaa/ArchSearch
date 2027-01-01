"""Check published inputs without fetching a model, loading the corpus or running retrieval."""

import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

from archsearch import evaluation
from archsearch.config import DATA_DIR

BENCHMARK = Path(__file__).resolve().parents[1] / "benchmarks" / "heldout-v1"


def test_frozen_heldout_inputs_and_translation_contracts() -> None:
    freeze = json.loads((BENCHMARK / "freeze.json").read_bytes())
    for name, digest in freeze["files_sha256"].items():
        assert hashlib.sha256((BENCHMARK / name).read_bytes()).hexdigest() == digest, name

    heldout = evaluation.load_queries(BENCHMARK / "queries.json")
    rubric = json.loads((BENCHMARK / "rubric.json").read_bytes())
    assert [pair.id for pair in heldout] == [f"t{n:02}" for n in range(1, 41)]
    assert set(rubric) == {pair.id for pair in heldout} and all(rubric.values())
    for booklet in (heldout[:20], heldout[20:]):
        assert Counter(pair.topic for pair in booklet) == {
            "专名与别名": 5, "主题与地域": 5, "多条件与跨资料取证": 5, "证据不足": 5,
        }

    for pairs, source, split in (
        (heldout, "expansions.json", "test"),
        (evaluation.load_queries(), "development-expansions.json", "dev"),
    ):
        assert evaluation.query_contract_hash(pairs) == freeze[f"{split}_query_contract"]
        translations = json.loads((BENCHMARK / source).read_bytes())
        assert len(evaluation._translations(translations, pairs)) == 2 * len(pairs)


def test_heldout_questions_do_not_reuse_historical_prompts() -> None:
    def normalize(text: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFKC", text).casefold() if c.isalnum())

    heldout = evaluation.load_queries(BENCHMARK / "queries.json")
    history = [
        row
        for path in DATA_DIR.glob("queries*.json")
        for row in json.loads(path.read_bytes())["queries"]
    ]
    for key in ("query_zh", "query_en"):
        fresh = {normalize(getattr(pair, key)) for pair in heldout}
        assert len(fresh) == 40
        assert fresh.isdisjoint(normalize(row[key]) for row in history)
