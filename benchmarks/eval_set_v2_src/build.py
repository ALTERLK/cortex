"""Build benchmarks/eval_set_v2.json from the v1 set plus the drafted batches.

    uv run python benchmarks/eval_set_v2_src/build.py           # validate + write
    uv run python benchmarks/eval_set_v2_src/build.py --check   # validate only

Every new question carries evidence: (source, quote) pairs. The build fails
unless each quote is found verbatim (whitespace-normalised) in its source
document, each evidence source is one of the expected sources, and every
expected source exists in the corpus. The section heading is derived from
the quote's position, so it cannot drift from the text.
"""

from __future__ import annotations

import collections
import importlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "corpus"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))

_ws = re.compile(r"\s+")
_cache: dict[str, str] = {}


def norm(text: str, join_hyphens: bool = True) -> str:
    # PDF text breaks lines after a hyphen. That hyphen is either a word
    # split ("rele-\nvance") or a real one ("English-\nto-German"); the
    # matcher tries both readings.
    text = text.replace("-\n", "" if join_hyphens else "-")
    return _ws.sub(" ", text).strip().lower()


def found(quote: str, text: str) -> bool:
    q = norm(quote)
    return q in norm(text) or q in norm(text, join_hyphens=False)


def doc_text(source: str) -> str:
    if source not in _cache:
        path = CORPUS / source
        if path.suffix == ".pdf":
            from cortex.ingest.loader import load_document

            _cache[source] = load_document(path).text
        else:
            _cache[source] = path.read_text(encoding="utf-8")
    return _cache[source]


_all: dict[str, str] = {}


def corpus_texts() -> dict[str, str]:
    """Every corpus document's text, PDFs as the ingest loader extracts them."""
    if not _all:
        for path in sorted(CORPUS.rglob("*")):
            if path.suffix in (".md", ".pdf"):
                source = path.relative_to(CORPUS).as_posix()
                _all[source] = doc_text(source)
    return _all


def section_of(text: str, quote: str) -> str | None:
    """Nearest markdown heading chain above the quote (md only)."""
    # The quote may span wrapped lines: match its first words with any
    # whitespace between them.
    words = quote.split()[:8]
    m = re.search(r"\s+".join(map(re.escape, words)), text)
    if not m:
        return None
    idx = m.start()
    chain: dict[int, str] = {}
    in_code = False
    for line in text[:idx].splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*(\{ #.*\})?\s*$", line)
        if m:
            level = len(m.group(1))
            chain = {k: v for k, v in chain.items() if k < level}
            chain[level] = m.group(2)
    return " > ".join(chain[k] for k in sorted(chain)) or None


def main() -> None:
    check_only = "--check" in sys.argv
    v1 = json.loads((ROOT / "benchmarks/eval_set.json").read_text(encoding="utf-8"))
    prefix = {"factual": "f", "crosslingual": "x", "multihop": "m", "followup": "u", "unanswerable": "n"}
    counters: collections.Counter = collections.Counter()
    out = []
    for item in v1:
        counters[item["category"]] += 1
        out.append(
            {"id": f"{prefix[item['category']]}{counters[item['category']]:03d}", "origin": "v1", **item}
        )

    errors: list[str] = []
    seen = {norm(i["question"]) for i in v1}
    for mod_path in sorted(HERE.glob("b[0-9]*.py")):
        mod = importlib.import_module(mod_path.stem)
        for item in mod.ITEMS:
            tag = f"{mod_path.stem}: {item['question'][:60]}"
            if norm(item["question"]) in seen:
                errors.append(f"duplicate question — {tag}")
            seen.add(norm(item["question"]))
            for s in item["expected_sources"]:
                if not (CORPUS / s).exists():
                    errors.append(f"missing source {s} — {tag}")
            if item["category"] == "unanswerable":
                if item["expected_sources"]:
                    errors.append(f"unanswerable with sources — {tag}")
                if not item.get("absent"):
                    errors.append(f"unanswerable without absent terms — {tag}")
                for term in item.get("absent", []):
                    rx = re.compile(term, re.I | re.S)
                    hits = [src for src, text in corpus_texts().items() if rx.search(text)]
                    if hits:
                        errors.append(f"absent term {term!r} found in {hits[:3]} — {tag}")
            elif not item["evidence"]:
                errors.append(f"no evidence — {tag}")
            if item["category"] == "followup" and not item.get("history"):
                errors.append(f"follow-up without history — {tag}")
            for ev in item["evidence"]:
                if ev["source"] not in item["expected_sources"]:
                    errors.append(f"evidence source not expected: {ev['source']} — {tag}")
                    continue
                if not (CORPUS / ev["source"]).exists():
                    continue
                text = doc_text(ev["source"])
                if not found(ev["quote"], text):
                    errors.append(f"quote not found in {ev['source']}: {ev['quote'][:70]!r} — {tag}")
                elif ev["source"].endswith(".md"):
                    ev["section"] = section_of(text, ev["quote"])
            counters[item["category"]] += 1
            out.append(
                {"id": f"{prefix[item['category']]}{counters[item['category']]:03d}", "origin": "v2", **item}
            )

    by_cat = collections.Counter(i["category"] for i in out)
    new = collections.Counter(i["category"] for i in out if i["origin"] == "v2")
    print(f"total {len(out)}  new {sum(new.values())}")
    for cat in prefix:
        print(f"  {cat:<13} {by_cat[cat]:>4}  (+{new[cat]})")
    if errors:
        print(f"\n{len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    if not check_only:
        dest = ROOT / "benchmarks/eval_set_v2.json"
        dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {dest.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
