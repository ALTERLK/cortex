"""Check the LLM judge against a human grader.

    uv run python scripts/judge_agreement.py sample    # write a blind grading sheet
    uv run python scripts/judge_agreement.py score     # after filling it in: agreement report

`sample` draws answerable questions from saved runs, stratified by category
and spread across runs (by default the single-pass RAG run and the agent
run, so that both weak and strong answers are graded). It writes:

  benchmarks/human_grading/sheet.md   — questions, reference and system answers, to read
  benchmarks/human_grading/sheet.csv  — one row per item: fill in `human_score` (1–5)
  benchmarks/human_grading/key.json   — the LLM judge's scores, kept out of the sheet
                                        so the human grades blind

`score` compares the two sets of scores and writes key metrics to
benchmarks/human_grading/agreement.json.

Scale (the judge's own rubric): correctness 1–5, "does it correctly and
completely answer the question" — 1 completely wrong, 5 fully correct and
complete.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = Path("benchmarks/human_grading")
RUBRIC = """\
| Score | Meaning |
|---|---|
| 5 | Correct and complete: everything the reference answer requires, nothing wrong |
| 4 | Correct, a minor detail missing or slightly imprecise |
| 3 | Partly correct: the core is there but an important part is missing or wrong |
| 2 | Mostly wrong or off-target, with a small correct piece |
| 1 | Wrong, irrelevant, or a refusal although the documents contain the answer |
"""


def _load_rows(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["results"]


def sample(args: argparse.Namespace) -> None:
    dataset = {q["question"]: q for q in json.loads(Path(args.dataset).read_text(encoding="utf-8"))}
    runs = {Path(p).stem: _load_rows(Path(p)) for p in args.runs}
    rng = random.Random(args.seed)

    cats = sorted({q["category"] for q in dataset.values() if q.get("answerable", True)})
    per_cat = args.n // len(cats)
    items = []
    used: set[str] = set()
    for cat in cats:
        run_names = list(runs)
        for k in range(per_cat):
            run = run_names[k % len(run_names)]
            pool = [
                r for r in runs[run] if r["category"] == cat and r["answerable"] and r["question"] not in used
            ]
            row = rng.choice(pool)
            used.add(row["question"])
            q = dataset[row["question"]]
            items.append(
                {
                    "item": 0,
                    "id": q["id"],
                    "run": run,
                    "category": cat,
                    "question": q["question"],
                    "history": q.get("history", []),
                    "reference": q["expected_answer"],
                    "answer": row.get("answer") or row["answer_preview"],
                    "llm_score": row["correctness"],
                }
            )
    rng.shuffle(items)  # mix categories and runs so neither is graded in a block
    for i, it in enumerate(items, 1):
        it["item"] = i

    OUT.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Human grading sheet",
        "",
        f"{len(items)} answers, shuffled. Grade each answer's **correctness** against the reference "
        "answer, the same scale the LLM judge uses. Enter scores in `sheet.csv` (`human_score`), "
        "or list them as `item: score`.",
        "",
        RUBRIC,
    ]
    for it in items:
        lines.append(f"## {it['item']}  ·  {it['category']}  ·  `{it['id']}`")
        for h in it["history"]:
            lines.append(f"> *{h['role']}:* {h['content']}")
        lines += [
            "",
            f"**Question:** {it['question']}",
            "",
            f"**Reference:** {it['reference']}",
            "",
            "**System answer:**",
            "",
            *[f"> {ln}" if ln else ">" for ln in it["answer"].splitlines()],
            "",
            "Score: ___",
            "",
        ]
    (OUT / "sheet.md").write_text("\n".join(lines), encoding="utf-8")
    with (OUT / "sheet.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "id", "category", "question", "human_score", "note"])
        for it in items:
            w.writerow([it["item"], it["id"], it["category"], it["question"], "", ""])
    (OUT / "key.json").write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(items)} items to {OUT}/sheet.md, sheet.csv and key.json")


def _kappa(a: list[int], b: list[int], labels: list[int], weights: str | None = None) -> float:
    """Cohen's kappa; weights=None (nominal) or 'quadratic' (ordinal)."""
    n, k = len(a), len(labels)
    idx = {lab: i for i, lab in enumerate(labels)}
    obs = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b, strict=False):
        obs[idx[x]][idx[y]] += 1 / n
    pa = [sum(row) for row in obs]
    pb = [sum(obs[i][j] for i in range(k)) for j in range(k)]

    def w(i: int, j: int) -> float:
        if weights == "quadratic":
            return ((i - j) / (k - 1)) ** 2
        return 0.0 if i == j else 1.0

    observed = sum(w(i, j) * obs[i][j] for i in range(k) for j in range(k))
    expected = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - observed / expected if expected else float("nan")


def _spearman(a: list[float], b: list[float]) -> float:
    def ranks(xs: list[float]) -> list[float]:
        order = sorted(range(len(xs)), key=lambda i: xs[i])
        r = [0.0] * len(xs)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
                j += 1
            for t in range(i, j + 1):
                r[order[t]] = (i + j) / 2 + 1
            i = j + 1
        return r

    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=False))
    va = sum((x - ma) ** 2 for x in ra) ** 0.5
    vb = sum((y - mb) ** 2 for y in rb) ** 0.5
    return cov / (va * vb) if va and vb else float("nan")


def score(args: argparse.Namespace) -> None:
    key = {it["item"]: it for it in json.loads((OUT / "key.json").read_text(encoding="utf-8"))}
    human: dict[int, int] = {}
    with (OUT / "sheet.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["human_score"].strip():
                human[int(row["item"])] = int(float(row["human_score"]))
    pairs = [(key[i]["llm_score"], human[i], key[i]) for i in sorted(human)]
    if not pairs:
        sys.exit("No human scores found in sheet.csv")
    llm = [int(round(p[0])) for p in pairs]
    hum = [p[1] for p in pairs]
    n = len(pairs)
    passed = lambda s: 1 if s >= 4 else 0  # noqa: E731 — "acceptable answer" threshold

    out = {
        "n": n,
        "exact_agreement": sum(a == b for a, b in zip(llm, hum, strict=False)) / n,
        "within_one": sum(abs(a - b) <= 1 for a, b in zip(llm, hum, strict=False)) / n,
        "pass_agreement": sum(passed(a) == passed(b) for a, b in zip(llm, hum, strict=False)) / n,
        "pass_kappa": _kappa([passed(x) for x in llm], [passed(x) for x in hum], [0, 1]),
        "weighted_kappa": _kappa(llm, hum, [1, 2, 3, 4, 5], "quadratic"),
        "spearman": _spearman(llm, hum),
        "mean_llm": sum(llm) / n,
        "mean_human": sum(hum) / n,
        "mean_llm_minus_human": sum(a - b for a, b in zip(llm, hum, strict=False)) / n,
        "llm_higher": sum(a > b for a, b in zip(llm, hum, strict=False)),
        "llm_lower": sum(a < b for a, b in zip(llm, hum, strict=False)),
    }
    by_cat: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for a, b, it in zip(llm, hum, [p[2] for p in pairs], strict=False):
        by_cat[it["category"]].append((a, b))
    out["by_category"] = {
        c: {
            "n": len(v),
            "exact": sum(a == b for a, b in v) / len(v),
            "pass_agreement": sum(passed(a) == passed(b) for a, b in v) / len(v),
            "mean_llm_minus_human": sum(a - b for a, b in v) / len(v),
        }
        for c, v in sorted(by_cat.items())
    }
    out["disagreements"] = [
        {"item": it["item"], "id": it["id"], "run": it["run"], "llm": a, "human": b}
        for a, b, it in zip(llm, hum, [p[2] for p in pairs], strict=False)
        if abs(a - b) >= 2
    ]

    (OUT / "agreement.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"n = {n}")
    for k in ("exact_agreement", "within_one", "pass_agreement"):
        print(f"  {k:<22} {out[k]:.1%}")
    for k in ("pass_kappa", "weighted_kappa", "spearman", "mean_llm", "mean_human", "mean_llm_minus_human"):
        print(f"  {k:<22} {out[k]:.3f}")
    print(f"  LLM higher / lower     {out['llm_higher']} / {out['llm_lower']}")
    for c, v in out["by_category"].items():
        print(
            f"  {c:<14} n={v['n']:>2}  exact {v['exact']:.0%}  pass-agree {v['pass_agreement']:.0%}  "
            f"LLM−human {v['mean_llm_minus_human']:+.2f}"
        )
    print(f"  {len(out['disagreements'])} items differ by 2 or more points")


def main() -> None:
    parser = argparse.ArgumentParser(description="LLM judge vs human grader agreement.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--dataset", default="benchmarks/eval_set_v2.json")
    s.add_argument(
        "--runs",
        nargs="+",
        default=["benchmarks/results/mode-1-rag.json", "benchmarks/results/mode-3-agent.json"],
    )
    s.add_argument("--n", type=int, default=40)
    s.add_argument("--seed", type=int, default=0)
    sub.add_parser("score")
    args = parser.parse_args()
    {"sample": sample, "score": score}[args.cmd](args)


if __name__ == "__main__":
    main()
