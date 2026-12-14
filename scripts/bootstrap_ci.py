"""95% confidence intervals for saved evaluation runs.

Usage:
    uv run python scripts/bootstrap_ci.py                         # every run in benchmarks/results
    uv run python scripts/bootstrap_ci.py --runs a.json b.json    # chosen runs
    uv run python scripts/bootstrap_ci.py --out benchmarks/results/ci/v2.json

Method: stratified percentile bootstrap. Each resample draws, within every
category, as many questions as the category has — with replacement — so the
category mix of the eval set stays fixed and only the question sample
varies. That is the uncertainty we care about: "would another set of
questions like these give the same number?" It does not include the
run-to-run noise of the model (answers and grades vary between identical
runs); see docs/evaluation.md.

Consecutive runs in a dashboard group (dense → hybrid → …, RAG → agent → …)
are also compared question by question: the paired difference and its
interval say whether a step is distinguishable from zero on this set.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from cortex.eval.runner import EvalReport, EvalResult


def _hit(r: EvalResult) -> float | None:
    return float(r.hit) if r.answerable else None


def _rr(r: EvalResult) -> float | None:
    return r.reciprocal_rank if r.answerable else None


def _refused(r: EvalResult) -> float | None:
    return (1.0 if r.correctness >= 4.0 else 0.0) if not r.answerable else None


def _grounded(r: EvalResult) -> float | None:
    if not r.answerable or r.grounded is None:
        return None
    return 1.0 if r.grounded else 0.0


def _correct_answerable(r: EvalResult) -> float | None:
    return r.correctness if r.answerable else None


# name → per-question value (None = question does not count for this metric)
METRICS = {
    "hit_rate": _hit,
    "mrr": _rr,
    "correctness": lambda r: r.correctness,
    "faithfulness": lambda r: r.faithfulness,
    "correctness_answerable": _correct_answerable,
    "refusal_accuracy": _refused,
    "grounded_rate": _grounded,
    "latency_s": lambda r: r.latency_ms / 1000,
    "llm_calls": lambda r: float(r.llm_calls),
    "tool_calls": lambda r: float(r.tool_calls),
    "agent_share": lambda r: float(r.mode == "agent"),
    "input_tokens": lambda r: float(r.input_tokens),
    "output_tokens": lambda r: float(r.output_tokens),
    "tokens": lambda r: float(r.input_tokens + r.output_tokens),
}


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else float("nan")


def _strata(results: list[EvalResult]) -> dict[str, list[int]]:
    out: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(results):
        out[r.category].append(i)
    return out


def _resample(strata: dict[str, list[int]], rng: random.Random) -> list[int]:
    idx: list[int] = []
    for members in strata.values():
        idx.extend(rng.choice(members) for _ in members)
    return idx


def _ci(samples: list[float], level: float = 0.95) -> tuple[float, float]:
    s = sorted(x for x in samples if x == x)  # drop NaN
    if not s:
        return float("nan"), float("nan")
    lo = s[int((1 - level) / 2 * (len(s) - 1))]
    hi = s[int((1 + level) / 2 * (len(s) - 1))]
    return lo, hi


def metric_cis(report: EvalReport, n: int, rng: random.Random) -> dict[str, dict]:
    results = report.results
    strata = _strata(results)
    metrics = dict(METRICS)
    if report.has_cost:
        # Cost per 1,000 questions at the prices stored with this run.
        price_in = report.meta.get("price_input_per_m", 0.0) / 1000
        price_out = report.meta.get("price_output_per_m", 0.0) / 1000
        metrics["cost_per_1000"] = lambda r: r.input_tokens * price_in + r.output_tokens * price_out
    out = {}
    for name, fn in metrics.items():
        values = [fn(r) for r in results]
        eligible = [v for v in values if v is not None]
        if not eligible:
            continue
        boots = [
            _mean([values[i] for i in _resample(strata, rng) if values[i] is not None]) for _ in range(n)
        ]
        lo, hi = _ci(boots)
        out[name] = {"value": _mean(eligible), "ci95": [lo, hi], "n": len(eligible)}
    return out


def category_cis(results: list[EvalResult], n: int, rng: random.Random) -> dict[str, dict]:
    out = {}
    for cat, members in sorted(_strata(results).items()):
        rows = [results[i] for i in members]
        cat_out = {}
        for name in ("hit_rate", "correctness"):
            values = [METRICS[name](r) for r in rows]
            if all(v is None for v in values):
                continue
            boots = [
                _mean([values[i] for i in (rng.randrange(len(rows)) for _ in rows) if values[i] is not None])
                for _ in range(n)
            ]
            cat_out[name] = {
                "value": _mean([v for v in values if v is not None]),
                "ci95": list(_ci(boots)),
                "n": sum(v is not None for v in values),
            }
        out[cat] = cat_out
    return out


def paired_diff(a: list[EvalResult], b: list[EvalResult], n: int, rng: random.Random) -> dict[str, dict]:
    """b minus a, question by question (matched on question text)."""
    by_q = {r.question: r for r in a}
    b_by_q = {r.question: r for r in b}
    if len(by_q) != len(a) or len(b_by_q) != len(b) or by_q.keys() != b_by_q.keys():
        raise ValueError("Paired runs must have the same unique questions")
    pairs = [(by_q[r.question], r) for r in b]
    if any((ra.category, ra.answerable) != (rb.category, rb.answerable) for ra, rb in pairs):
        raise ValueError("Paired runs must share category and answerability labels")
    strata: dict[str, list[int]] = defaultdict(list)
    for i, (ra, _) in enumerate(pairs):
        strata[ra.category].append(i)
    out = {}
    for name in ("hit_rate", "mrr", "correctness"):
        fn = METRICS[name]
        diffs = [None if fn(ra) is None else fn(rb) - fn(ra) for ra, rb in pairs]
        point = _mean([d for d in diffs if d is not None])
        boots = []
        for _ in range(n):
            idx = _resample(strata, rng)
            boots.append(_mean([diffs[i] for i in idx if diffs[i] is not None]))
        lo, hi = _ci(boots)
        out[name] = {"delta": point, "ci95": [lo, hi], "excludes_zero": lo > 0 or hi < 0}
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Bootstrap confidence intervals for eval runs.")
    parser.add_argument("--results-dir", default="benchmarks/results")
    parser.add_argument("--runs", nargs="*", help="Result files (default: every *.json in --results-dir)")
    parser.add_argument("--n", type=int, default=10_000, help="Bootstrap resamples")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", default=None, help="Write the intervals as JSON here")
    args = parser.parse_args()

    paths = [Path(p) for p in args.runs] if args.runs else sorted(Path(args.results_dir).glob("*.json"))
    reports = {p.stem: EvalReport.load(p) for p in paths}
    rng = random.Random(args.seed)

    out: dict = {
        "method": "stratified percentile bootstrap by category",
        "resamples": args.n,
        "seed": args.seed,
        "runs": {},
        "steps": [],
    }
    for name, rep in reports.items():
        out["runs"][name] = {
            "label": rep.meta.get("label", name),
            "group": rep.meta.get("group"),
            "order": rep.meta.get("order", 0),
            "questions": len(rep.results),
            "metrics": metric_cis(rep, args.n, rng),
            "by_category": category_cis(rep.results, args.n, rng),
        }

    groups: dict[str, list[str]] = defaultdict(list)
    for name, run in sorted(out["runs"].items(), key=lambda kv: (kv[1]["group"] or "", kv[1]["order"])):
        groups[run["group"] or ""].append(name)
    for members in groups.values():
        pairs = list(zip(members, members[1:], strict=False))
        if len(members) > 2:
            pairs.append((members[0], members[-1]))  # first row → last row, the whole ladder
        for prev, cur in pairs:
            out["steps"].append(
                {
                    "from": prev,
                    "to": cur,
                    "diff": paired_diff(reports[prev].results, reports[cur].results, args.n, rng),
                }
            )

    def pct(m: dict) -> str:
        return f"{m['value']:.1%} [{m['ci95'][0]:.1%}, {m['ci95'][1]:.1%}]"

    def num(m: dict, digits: int = 2) -> str:
        return f"{m['value']:.{digits}f} [{m['ci95'][0]:.{digits}f}, {m['ci95'][1]:.{digits}f}]"

    for g, members in groups.items():
        print(f"\n## {g or 'runs'}")
        hit_label = "Hit-rate@5" if g == "retrieval" else "Source found"
        print(f"| Run | n | {hit_label} | MRR | Correctness | Refusals |")
        print("|---|---|---|---|---|---|")
        for name in members:
            run = out["runs"][name]
            m = run["metrics"]
            print(
                f"| {run['label']} | {run['questions']} | {pct(m['hit_rate'])} | {num(m['mrr'], 3)} | "
                f"{num(m['correctness'])} | {pct(m['refusal_accuracy'])} |"
            )
    print("\n## Paired steps (later minus earlier)")
    for step in out["steps"]:
        d = step["diff"]
        parts = [
            f"{k} {v['delta']:+.3f} [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]"
            f"{' *' if v['excludes_zero'] else ''}"
            for k, v in d.items()
        ]
        print(f"- {step['from']} → {step['to']}: " + "; ".join(parts))
    print("\n(* = 95% interval excludes zero)")

    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved {args.out}")


if __name__ == "__main__":
    main()
