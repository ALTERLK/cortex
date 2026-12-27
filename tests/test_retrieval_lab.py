"""Keep the portable lab tied to the saved v2 runs, without network calls."""

import json
from collections import Counter
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import pytest

# The builder lives outside the installed Python package.
lab = SimpleNamespace(**run_path(str(Path(__file__).parents[1] / "scripts/build_retrieval_lab.py")))


def test_packaged_lab_is_current():
    assert (lab.STATIC / "lab.html").read_text(encoding="utf-8") == lab.render()


def test_report_alignment_and_transitions():
    data = lab.build_data()
    rows = data["questions"]
    assert data["total"] == 251
    assert len(rows) == 201
    assert data["hits"] == [157, 168, 179, 190]
    changes = Counter((bool(q["stages"][0]["rank"]), bool(q["stages"][-1]["rank"])) for q in rows)
    assert changes[False, True] == 36
    assert changes[True, False] == 3
    example = next(q for q in rows if q["id"] == "u044")
    assert [r["rank"] for r in example["stages"]] == [0, 0, 4, 1]
    assert len(example["history"]) == 2
    assert example["evidence"][0]["source"] == example["expected"][0]


def test_refuse_unrelated_reports():
    question = {"question": "Example?", "category": "factual", "id": "f001"}
    with pytest.raises(ValueError, match="Misaligned"):
        lab.stage_result(question, {"question": "Other?"})


def test_json_cannot_close_the_script_element():
    value = {"answer": "</script><em>sample</em>"}
    encoded = lab.serialized(value)
    assert "<" not in encoded
    assert json.loads(encoded) == value
