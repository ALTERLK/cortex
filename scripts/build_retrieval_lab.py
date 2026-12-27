"""Build the static retrieval comparison from the four recorded v2 reports.

Run python scripts/build_retrieval_lab.py from any directory. The lab runs
inside the API's static mount and also opens directly from the checkout.
Use --offline FILE to embed the licensed fonts for a portable copy.
"""

import argparse
import base64
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "frontend/lab"
STATIC = ROOT / "src/cortex/api/static"
BENCH = ROOT / "benchmarks"
REPORTS = (
    "retrieval-1-dense",
    "retrieval-2-hybrid",
    "retrieval-3-hybrid-rerank",
    "retrieval-4-hybrid-rerank-rewrite",
)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def answer_text(raw):
    """Some saved answers contain a JSON envelope instead of plain text."""
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return raw
    if isinstance(data, dict):
        for key in ("answer", "reply"):
            if isinstance(data.get(key), str):
                return data[key]
    return raw


def stage_result(question, result):
    if result["question"] != question["question"] or result["category"] != question["category"]:
        raise ValueError(f"Misaligned report at {question['id']}")
    answerable = question["category"] != "unanswerable"
    if result["answerable"] != answerable:
        raise ValueError(f"Answerability differs at {question['id']}")
    if not answerable:
        return None
    paths = result["retrieved_sources"]
    if len(paths) != 5:
        raise ValueError(f"Expected five retrieval slots at {question['id']}")
    rank = next((i for i, path in enumerate(paths, 1) if path in question["expected_sources"]), 0)
    if bool(rank) != result["hit"] or not math.isclose(result["reciprocal_rank"], 1 / rank if rank else 0):
        raise ValueError(f"Recorded hit or rank differs at {question['id']}")
    return {
        "rank": rank,
        "paths": paths,
        "ms": result["latency_ms"],
        "score": result["correctness"],
        "answer": answer_text(result["answer"]),
    }


def build_data():
    questions = read_json(BENCH / "eval_set_v2.json")
    reports = [read_json(BENCH / "results" / f"{name}.json") for name in REPORTS]
    if len({q["id"] for q in questions}) != len(questions):
        raise ValueError("Duplicate question ID")
    rows = []
    for q, *results in zip(questions, *(r["results"] for r in reports), strict=True):
        stages = [stage_result(q, result) for result in results]
        if q["category"] == "unanswerable":
            continue
        rows.append(
            {
                "id": q["id"],
                "question": q["question"],
                "category": q["category"],
                "expected": q["expected_sources"],
                "reference": q["expected_answer"],
                "evidence": q.get("evidence", []),
                "history": q.get("history", []),
                "stages": stages,
            }
        )
    hits = [sum(bool(row["stages"][i]["rank"]) for row in rows) for i in range(len(reports))]
    for count, report in zip(hits, reports, strict=True):
        summary = report["summary"]
        if summary["answerable"] != len(rows) or not math.isclose(summary["hit_rate"], count / len(rows)):
            raise ValueError("Hit@5 differs from the saved report")
    return {"questions": rows, "reports": REPORTS, "hits": hits, "total": len(questions)}


def serialized(data):
    # Prevent text in a model response from closing the JSON script element.
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace(
        "<", r"\u003c"
    )


def render(offline=False):
    html = (SOURCE / "lab.html").read_text(encoding="utf-8")
    css = (SOURCE / "lab.css").read_text(encoding="utf-8")
    if offline:
        for name in ("InterVariable.woff2", "JetBrainsMono-Regular.woff2"):
            font = base64.b64encode((STATIC / "fonts" / name).read_bytes()).decode("ascii")
            css = css.replace(f"fonts/{name}", "data:font/woff2;base64," + font)
        notices = "\n\n".join(
            (STATIC / "fonts" / f"OFL-{name}.txt").read_text(encoding="utf-8")
            for name in ("Inter", "JetBrainsMono")
        )
        html = html.replace("</body>", "<!--\n" + notices + "\n-->\n</body>")
    return (
        html.replace("__STYLE__", css)
        .replace("__PROGRAM__", (SOURCE / "lab.js").read_text(encoding="utf-8"))
        .replace("__DATA__", serialized(build_data()))
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", type=Path, help="write a standalone preview with embedded fonts")
    args = parser.parse_args()
    destination = args.offline or STATIC / "lab.html"
    destination.write_text(render(offline=bool(args.offline)), encoding="utf-8", newline="\n")
    print(f"Wrote {destination.name} ({destination.stat().st_size:,} bytes)")
