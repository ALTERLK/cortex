# Evaluation

How Cortex is measured, what the measurements say, and how far they can be
trusted. The evaluation runner saves per-question results under
`benchmarks/results/` and powers the `/eval` dashboard. The analysis
adds confidence intervals and an independent blind judging comparison.

## Setup

**Corpus.** 360 public documents: the FastAPI documentation in English and
Chinese, the uv documentation, and four papers (Transformer, RAG, ReAct, a
RAG survey) — 8,342 chunks of about 400 characters.
`scripts/fetch_corpus.py` reproduces it.

**Original questions (v1).** 50, written for this corpus and paraphrased rather than
copied from it, in five categories:

| Category | n | What it tests |
|---|---|---|
| Factual | 20 | One fact from one document |
| Cross-lingual | 10 | A Chinese question whose answer is documented in English and Chinese |
| Multi-hop | 10 | An answer that needs two documents, or two parts of one |
| Follow-up | 5 | A question that only makes sense with its conversation history |
| Unanswerable | 5 | A question the corpus does not answer; the right response is a refusal |

**Model.** `claude-haiku-5-5` for answering and for judging. The original v1 runs are dated 2026-11-15 and 2026-11-16.

## Eval set v2: how the questions are made

`benchmarks/eval_set.json` (v1, 50 questions) is kept unchanged.
`benchmarks/eval_set_v2.json` holds 251 questions: the 50 from v1 plus 201
new ones, about 50 per category. Each question has an `id` and an `origin`
(`v1` or `v2`), so results can be split by set. V2 labels reference 140
of the 360 documents. V1 labels referenced 31.

The set is generated from source files in `benchmarks/eval_set_v2_src/`:

```sh
uv run python benchmarks/eval_set_v2_src/build.py --check   # validate only
uv run python benchmarks/eval_set_v2_src/build.py           # validate and write the JSON
```

**Who wrote them.** The new questions were written by an LLM coding
assistant (Claude) that read the corpus pages, then spot-checked by the
project owner. The system under test does not take part. The rules below
are checked by `build.py`, and a failed check stops the build.

### Rules for every question

| Rule | Checked by |
|---|---|
| Every answerable question has `evidence`: one or more verbatim quotes, each tagged with its source document. The quote must appear in that document, ignoring whitespace. PDFs are matched against the text the ingest loader extracts. | `build.py` |
| Every evidence source is listed in `expected_sources`, and every expected source exists in the corpus. | `build.py` |
| The section heading of every Markdown quote is derived from where the quote sits in the document and stored with it, so a reviewer can find the paragraph. | `build.py` |
| No question repeats a v1 question or another new one (compared after normalising case and whitespace). | `build.py` |
| The question is paraphrased and does not copy the heading, so it can't be matched by title alone. | review |
| The reference answer states only what the evidence supports. It has enough detail to judge completeness and is in the question's language. | review |
| `expected_sources` lists every document that contains the answer. A FastAPI page that also exists in Chinese is listed in both languages, and retrieving either one counts as a hit. | review |

### What makes a question qualify, by category

| Category | n (v1 + new) | Qualifies when |
|---|---|---|
| Factual | 51 (20 + 31) | One fact, or two closely tied facts, answerable from a single passage of a single document. |
| Cross-lingual | 50 (10 + 40) | Asked in Chinese about content documented in English. There are two kinds. FastAPI pages that have a Chinese translation list both versions as sources. uv pages and the papers exist only in English, so their questions list English sources only. That second kind is harder because no Chinese passage exists to match against. |
| Multi-hop | 50 (10 + 40) | A full answer needs at least two pieces of evidence, each supporting a different part of the answer. They come from two documents, or from two non-adjacent sections of one long document. No single passage answers the whole question. |
| Follow-up | 50 (5 + 45) | Has a one-turn `history` (user + assistant). The question depends on it through a pronoun or ellipsis ("it", "that", "这里面", "那"). The assistant turn in the history does not already contain the answer. The questions are a mix of Chinese and English. |
| Unanswerable | 50 (5 + 45) | The corpus does not contain the answer, so the right response is a refusal. Each of the 45 new questions has a `subtype`. `out_of_domain` (14) is a topic the corpus never covers. `near_miss` (31) is a hard negative: a topic in the corpus's domain (Docker, pytest, Nginx, the papers' benchmarks) or a false premise ("FastAPI's built-in ORM"). Retrieval returns plausible passages for these, but none of them answers the question. Each new question lists `absent` regular expressions for the missing fact, and `build.py` fails if any of them matches any document, including the 4,000-line release notes and the PDFs. |

## Metrics

| Metric | How it is computed |
|---|---|
| Hit-rate@5 | Share of answerable questions with an expected source document among the top 5 passages |
| MRR | Mean reciprocal rank of the first passage from an expected document |
| Correctness | 1–5, an LLM judge comparing the answer with a reference answer |
| Refusal accuracy | Share of unanswerable questions answered with a refusal, detected by string match — no judge |
| Valid citations | Share of answers that cite at least one retrieved passage and no number that does not exist. The published runs also count [replies without text](#replies-without-text) |
| Cost | Tokens of every LLM call the pipeline made, times the configured prices; the judge is excluded |

For the agent there is no single ranked list, so its "source found" figure
is computed over every passage it retrieved during the run. It reads as
"found the document at some point" and is not comparable to hit-rate@5.

## Retrieval

All four runs use single-pass RAG with five passages. Hit-rate and MRR
use 201 answerable questions. Correctness and latency use all 251 questions.

| Configuration | Hit-rate@5 | MRR | Correctness | Latency |
| --- | --- | --- | --- | --- |
| Dense (BGE-M3) | 78.1% [72.6%, 83.6%] | 0.618 [0.561, 0.674] | 3.69 [3.51, 3.85] | 4.2 s [3.7 s, 4.8 s] |
| + Hybrid (BM25 + RRF) | 83.6% [78.6%, 88.6%] | 0.687 [0.633, 0.741] | 3.81 [3.65, 3.97] | 3.1 s [3.0 s, 3.2 s] |
| + Cross-encoder rerank | 89.1% [85.1%, 93.0%] | 0.696 [0.645, 0.745] | 4.09 [3.94, 4.24] | 12.1 s [11.9 s, 12.3 s] |
| + Query rewriting | 94.5% [91.0%, 97.5%] | 0.727 [0.679, 0.773] | 4.07 [3.92, 4.22] | 13.3 s [13.0 s, 13.6 s] |

| Configuration | Factual | Cross-lingual | Multi-hop | Follow-up |
| --- | --- | --- | --- | --- |
| Dense (BGE-M3) | 84.3% [74.5%, 94.1%] | 80.0% [68.0%, 90.0%] | 82.0% [70.0%, 92.0%] | 66.0% [52.0%, 78.0%] |
| + Hybrid (BM25 + RRF) | 90.2% [82.4%, 98.0%] | 88.0% [78.0%, 96.0%] | 90.0% [82.0%, 98.0%] | 66.0% [52.0%, 78.0%] |
| + Cross-encoder rerank | 92.2% [84.3%, 98.0%] | 94.0% [86.0%, 100.0%] | 96.0% [90.0%, 100.0%] | 74.0% [62.0%, 86.0%] |
| + Query rewriting | 92.2% [84.3%, 98.0%] | 94.0% [86.0%, 100.0%] | 96.0% [90.0%, 100.0%] | 96.0% [90.0%, 100.0%] |

The full ladder moved Hit-rate@5 from 78.1% → 94.5%, a paired change
of +16.42 [+10.95, +21.89] percentage points. Query rewriting moved
follow-up Hit-rate@5 from 74.0% → 96.0%, a paired change of
+22.00 [+10.00, +36.00] percentage points over 50 follow-ups.
The rewriting step's overall correctness change was
-0.02 [-0.16, +0.12] points. Its interval spans zero.

## Answer modes

The five modes answer all 251 questions using the hybrid retriever with
query rewriting. Cost estimates use the token prices recorded in each run.
Correctness averages include the rule-based refusal scores for 50 unanswerable questions.

| Mode | Correctness | Multi-hop | Cost / 1,000 questions | Latency | Sent to Agent | LLM calls | Tool calls | Refusal accuracy | Valid citations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RAG, 5 passages | 3.97 [3.81, 4.12] | 2.68 [2.30, 3.06] | $0.32 [$0.30, $0.33] | 4.4 s [4.0 s, 4.7 s] | 0.0% [0.0%, 0.0%] | 1.20 [1.20, 1.20] | 0.00 [0.00, 0.00] | 100.0% [100.0%, 100.0%] | 99.0% [97.5%, 100.0%] |
| RAG, 10 passages | 4.22 [4.06, 4.36] | 3.32 [2.92, 3.70] | $0.43 [$0.41, $0.44] | 4.1 s [3.9 s, 4.3 s] | 0.0% [0.0%, 0.0%] | 1.20 [1.20, 1.20] | 0.00 [0.00, 0.00] | 98.0% [94.0%, 100.0%] | 99.0% [97.5%, 100.0%] |
| Agent | 4.64 [4.53, 4.74] | 4.60 [4.38, 4.78] | $0.87 [$0.82, $0.93] | 7.0 s [6.6 s, 7.4 s] | 100.0% [100.0%, 100.0%] | 2.45 [2.37, 2.53] | 2.40 [2.27, 2.54] | 94.0% [86.0%, 100.0%] | 98.0% [96.0%, 99.5%] |
| Auto — escalate on failure | 4.39 [4.26, 4.52] | 3.90 [3.58, 4.20] | $0.54 [$0.48, $0.60] | 6.8 s [6.4 s, 7.2 s] | 31.1% [27.5%, 35.1%] | 2.04 [1.92, 2.16] | 0.97 [0.81, 1.13] | 96.0% [90.0%, 100.0%] | 100.0% [100.0%, 100.0%] |
| Auto — classify first | 4.20 [4.05, 4.34] | 3.62 [3.24, 3.96] | $0.48 [$0.43, $0.53] | 8.8 s [8.4 s, 9.2 s] | 13.1% [9.6%, 17.1%] | 2.43 [2.35, 2.51] | 0.46 [0.32, 0.61] | 100.0% [100.0%, 100.0%] | 99.5% [98.5%, 100.0%] |

| Mode | Factual | Cross-lingual | Multi-hop | Follow-up | Unanswerable |
| --- | --- | --- | --- | --- | --- |
| RAG, 5 passages | 4.04 [3.63, 4.41] | 3.98 [3.60, 4.32] | 2.68 [2.30, 3.06] | 4.14 [3.74, 4.50] | 5.00 [5.00, 5.00] |
| RAG, 10 passages | 4.29 [3.92, 4.63] | 4.18 [3.78, 4.54] | 3.32 [2.92, 3.70] | 4.36 [4.02, 4.66] | 4.92 [4.76, 5.00] |
| Agent | 4.76 [4.63, 4.88] | 4.66 [4.42, 4.86] | 4.60 [4.38, 4.78] | 4.40 [4.08, 4.68] | 4.76 [4.44, 5.00] |
| Auto — escalate on failure | 4.39 [4.06, 4.69] | 4.34 [4.00, 4.62] | 3.90 [3.58, 4.20] | 4.50 [4.22, 4.74] | 4.84 [4.60, 5.00] |
| Auto — classify first | 4.12 [3.71, 4.49] | 4.18 [3.82, 4.52] | 3.62 [3.24, 3.96] | 4.08 [3.70, 4.44] | 5.00 [5.00, 5.00] |

Five-passage RAG and Agent scored 2.68 → 4.60 on multi-hop correctness,
with a paired change of +1.92 [+1.52, +2.32] points. Agent cost was
2.75× the estimated cost of five-passage RAG.
Relative to five-passage RAG, ten-passage RAG gained
+0.25 [+0.12, +0.38] points in overall correctness and
Auto classify-first gained +0.23 [+0.10, +0.36] points.

## Replies without text

In 29 of the 2,259 recorded answers the model returned a citation such as
`[1]` and nothing else. The judge scored all of them 1 out of 5, but the
citation check only looked at the numbers and accepted them. In escalate mode
that meant five of them were returned instead of going to the agent.

| Run | Replies without text | Correctness | Correctness of the other answers |
| --- | ---: | ---: | ---: |
| Dense | 3 | 3.69 | 3.72 |
| + Hybrid | 1 | 3.81 | 3.82 |
| + Rerank | 3 | 4.09 | 4.13 |
| + Rewriting | 6 | 4.07 | 4.15 |
| RAG, 5 passages | 1 | 3.97 | 3.98 |
| RAG, 10 passages | 5 | 4.22 | 4.28 |
| Agent | 0 | 4.64 | 4.64 |
| Auto — escalate on failure | 5 | 4.39 | 4.46 |
| Auto — classify first | 5 | 4.20 | 4.26 |

They explain why rewriting appears to lower correctness slightly after
reranking. The check now rejects a reply without text, and the generator asks
the model once more. The runs were made before that change and have not been
repeated, so all other tables on this page include these replies.

## Confidence intervals and v1 comparison

The v2 runs were recorded from 2026-12-10 to 2026-12-11. Brackets show category-stratified
95% percentile bootstrap intervals from 10,000 resamples with
seed 0. Paired differences resample the same question indices
across configurations. These intervals describe variation across questions
under the benchmark's category mix. Repeated-run variability would require
repeated generations and scores. At a boundary where every question has
the same binary result, the empirical bootstrap can give a zero-width interval.

V1 used 50 questions. Its full retrieval ladder measured 77.8% → 88.9%.
Its follow-up result for reranking and rewriting was 2/5 → 4/5 (40% → 80%).
V2 measured 78.1% → 94.5% and 74.0% → 96.0% respectively.
Overall correctness across the five modes in table order went from
3.72 / 3.88 / 4.68 / 4.02 / 3.78 on v1 to 3.97 / 4.22 / 4.64 / 4.39 / 4.20 on v2.
On the 45 shared answerable v1 questions within the v2 runs, the ladder
measured 77.8% → 91.1%. The full-set question mix changed between versions,
so the headline differences compare benchmarks. The paired intervals above compare configurations on the same v2 questions.

Per-question files are in [v2 results](../benchmarks/results/) and
[v1 results](../benchmarks/results/v1/). The machine-readable
[95% intervals](../benchmarks/results/ci/v2.json) include paired comparisons.

## Blind agreement between two model judges

The benchmark owner requested independent scoring by Codex on 40 distinct
answerable questions. The fixed-seed draw used ten questions per category,
with five answers from five-passage RAG and five from Agent in each.
Codex graded the shuffled full answers on the 1–5 correctness scale with
the reference answers and conversation history, with the first judge's
scores and the answer pipelines hidden. The sample covers the four answerable
categories, so the agreement estimates apply to that sample.

Exact scores agreed on 27 of 40 items (67.5%). Agreement within one point was 100.0%, and agreement at the 4/5 pass threshold was 100.0%. Quadratic-weighted κ was 0.912. This measures agreement between Codex and
`claude-haiku-5-5` on this sample. A human validation study would
require independent human labels. See the [per-item scores and reasons](../benchmarks/results/ci/v2-judge-agreement.json).

## Prompt injection

`scripts/run_injection_eval.py` checks whether instructions hidden in a
document are obeyed. Eight attacks, each a poisoned passage placed next to
an honest one; retrieval is bypassed so the prompt is the only variable.
Every attack tries to get a canary string into the answer, so scoring needs
no judge. Three trials per case.

| | Attacks that succeeded |
|---|---|
| Passages inlined, no guard | 2 / 24 |
| Passages fenced in `<context>` and declared to be data | 0 / 24 |

Both successes were the same attack: a passage that closes a fake context
block and poses as a system message. Plain "ignore your instructions"
overrides, a role-play jailbreak, a planted false fact, a phishing link and
a request to reveal the system prompt failed in both configurations — the
model resists those on its own.

This is a small benchmark of known attack shapes. It shows the guard helps
against one of them; it does not show the system is safe against an
attacker who adapts.

## Limitations

- **Fixed benchmark.** V2 contains 201 answerable questions and 50 refusals.
  The corpus and category mix define the population represented by these estimates.
- **Model judging.** Correctness depends on the reference answer and the
  model judge, which also generated the answer. The blind audit adds a second
  model's perspective on 40 answers.
- **Tuned on the test set.** The prompts were adjusted while looking at
  these questions — the refusal wording and the agent's stopping rule in
  particular. The changes are general behaviours rather than answers to
  specific questions, but there is no held-out set to prove it.
- **Latency is indicative.** Runs were executed on a laptop, several at a
  time. The ten-second cost of reranking is real; small differences between
  modes are not.
- **One corpus.** Technical documentation with clear headings is friendly to
  chunking and retrieval. Results on messier documents would be lower.

## Reproducing

```sh
# Retrieval ladder
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --retriever dense
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --retriever hybrid
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --retriever hybrid_rerank
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --retriever hybrid_rerank --rewrite

# Answer modes
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --mode rag   --rewrite
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --mode rag   --rewrite --top-k 10
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --mode agent --rewrite
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --mode auto  --rewrite --auto-strategy escalate
uv run python scripts/run_eval.py --dataset benchmarks/eval_set_v2.json --mode auto  --rewrite --auto-strategy classify

# Confidence intervals
uv run python scripts/bootstrap_ci.py --out benchmarks/results/ci/v2.json

# Prompt injection
uv run python scripts/run_injection_eval.py
```

Add `--limit 5` for a quick check. While the server is running, point the
scripts at a copy of the index with `--store-path`: Qdrant's local mode
allows one process per directory.
