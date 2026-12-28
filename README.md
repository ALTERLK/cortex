# Cortex

[![CI](https://github.com/ALTERLK/cortex/actions/workflows/ci.yml/badge.svg)](https://github.com/ALTERLK/cortex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](pyproject.toml)

**English** · [简体中文](README.zh-CN.md)

Cortex answers questions about your own documents and shows the passages behind each answer: where
they ranked in every retrieval step and what the answer cost. Retrieval, the agent loop and the
evaluation harness are the project's own code, without a RAG or agent framework.

The [retrieval lab](https://alterlk.github.io/cortex/) replays a 251-question benchmark in the browser. Pick a question and compare
what each step ranked first. In [this follow-up](https://alterlk.github.io/cortex/#q=u044&stage=1), dense search missed the expected
guide in its first five results; [after reranking and rewriting](https://alterlk.github.io/cortex/#q=u044&stage=4) it came first.
[The next question](https://alterlk.github.io/cortex/#q=u045&stage=4) goes the other way. The [recorded answers](https://alterlk.github.io/cortex/chat.html) and
the [evaluation runs](https://alterlk.github.io/cortex/eval.html) have their own pages. To ask about your own files,
[run Cortex locally](#quickstart).

[![Asking a question and opening the evidence behind the answer](docs/assets/demo.gif)](https://alterlk.github.io/cortex/chat.html)

<sub>The full two-minute walkthrough is attached to the
[latest release](https://github.com/ALTERLK/cortex/releases/latest).</sub>

## What it does

- **Cited answers.** Click a citation to read the passage. Cortex flags
  answers with no citations or with numbers that match no source.
- **Hybrid retrieval.** Embeddings (BGE-M3) and a hand-written BM25 fused by
  reciprocal rank, with optional cross-encoder reranking and rewriting of
  follow-up questions. Chinese questions work over English documents.
- **An agent that searches for itself.** A tool-use loop with a tool
  registry, citation numbers that stay stable across searches, a token
  budget, and compaction of old tool results.
- **Retrieval inspector (React + TypeScript).** Click a citation to jump
  to its passage in **Sources**. Compare vector and keyword rankings, fusion
  scores and reranker scores. Open **Trace** to see query rewrites, time
  spent on each step, LLM calls, token usage and estimated cost.
- **An evaluation harness** that scores retrieval, answer correctness,
  refusals and citations, and records tokens, latency and cost per question.
- **Runs locally.** Embedding and search are on your machine; the only
  network dependency is the LLM, through any OpenAI-compatible endpoint.

## Measured

The benchmark has 251 questions in five categories over 360 documents.
`claude-haiku-5-5` generates and grades the answers. Cells show the estimate
and its 95% interval. See the [evaluation method](docs/evaluation.md) and the
complete [95% confidence intervals](benchmarks/results/ci/v2.json).

**Retrieval**

| Configuration | Hit-rate@5 | MRR | Correctness |
| --- | --- | --- | --- |
| Dense (BGE-M3) | 78.1% [72.6%, 83.6%] | 0.618 [0.561, 0.674] | 3.69 [3.51, 3.85] |
| + Hybrid (BM25 + RRF) | 83.6% [78.6%, 88.6%] | 0.687 [0.633, 0.741] | 3.81 [3.65, 3.97] |
| + Cross-encoder rerank | 89.1% [85.1%, 93.0%] | 0.696 [0.645, 0.745] | 4.09 [3.94, 4.24] |
| + Query rewriting | 94.5% [91.0%, 97.5%] | 0.727 [0.679, 0.773] | 4.07 [3.92, 4.22] |

**Answer modes**

| Mode | Correctness | Multi-hop | Cost / 1,000 questions | Latency | Sent to Agent |
| --- | --- | --- | --- | --- | --- |
| RAG, 5 passages | 3.97 [3.81, 4.12] | 2.68 [2.30, 3.06] | $0.32 [$0.30, $0.33] | 4.4 s [4.0 s, 4.7 s] | 0.0% [0.0%, 0.0%] |
| RAG, 10 passages | 4.22 [4.06, 4.36] | 3.32 [2.92, 3.70] | $0.43 [$0.41, $0.44] | 4.1 s [3.9 s, 4.3 s] | 0.0% [0.0%, 0.0%] |
| Agent | 4.64 [4.53, 4.74] | 4.60 [4.38, 4.78] | $0.87 [$0.82, $0.93] | 7.0 s [6.6 s, 7.4 s] | 100.0% [100.0%, 100.0%] |
| Auto — escalate on failure | 4.39 [4.26, 4.52] | 3.90 [3.58, 4.20] | $0.54 [$0.48, $0.60] | 6.8 s [6.4 s, 7.2 s] | 31.1% [27.5%, 35.1%] |
| Auto — classify first | 4.20 [4.05, 4.34] | 3.62 [3.24, 3.96] | $0.48 [$0.43, $0.53] | 8.8 s [8.4 s, 9.2 s] | 13.1% [9.6%, 17.1%] |

- Escalating only unresolved questions to the agent reduced estimated LLM cost by
  **38%** compared with always using the agent. Mean correctness fell from 4.64 to 4.39 out of 5.
- Hit-rate@5 on the 201 answerable questions was **78.1% → 94.5%**. The
  paired change was +16.42 [+10.95, +21.89] percentage points.
- Follow-up hit-rate after reranking and after rewriting was **74.0% → 96.0%**
  over 50 questions. The paired change was +22.00 [+10.00, +36.00] percentage points.
- RAG with five passages and Agent scored **2.68 → 4.60** on multi-hop correctness.
  The paired change was +1.92 [+1.52, +2.32] points. The estimated Agent cost was
  2.75× that of five-passage RAG.
- Increasing RAG from five to ten passages improved overall correctness by
  +0.25 [+0.12, +0.38] points. Auto classify-first improved it by
  +0.23 [+0.10, +0.36] points relative to five-passage RAG.

![Evaluation dashboard](docs/assets/eval.png)

## Quickstart

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```sh
uv sync                                   # install
cp .env.example .env                      # set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
uv run python scripts/fetch_corpus.py     # optional: fetch the 360-document demo corpus
uv run python scripts/ingest.py corpus    # build the index (downloads BGE-M3, ~2.3 GB, once)
```

Then start it on Windows:

```powershell
.\start.bat
```

or on macOS and Linux:

```sh
./start.sh
```

The launcher checks the key, the index, the model cache and the provider,
picks a free port, and opens the browser. To try it without the corpus,
index the sample document instead: `uv run python scripts/ingest.py examples`.

Tests run offline, with no API key: `uv run pytest`.

![The evidence panel lists each passage with its embedding rank, keyword rank and fused score](docs/assets/evidence.png)

### Developing the retrieval inspector

The repository includes the compiled panel. You can run Cortex without
Node.js or a frontend build. To change the panel, edit
[frontend/inspector.tsx](frontend/inspector.tsx). With Node.js 22 and
Chrome installed, run these commands from the repository root.

```sh
cd frontend
npm ci
npm test
```

The test command type-checks the TypeScript, bundles the panel with esbuild
and opens the chat page in headless Chrome. Playwright simulates a delayed
streaming response to test refresh, citation navigation, the timing waterfall
and language switching without an API key. See the [frontend guide](frontend/README.md)
for the build instructions.

## How it works

```mermaid
flowchart LR
    Q[question] --> M{mode}
    M -->|rag| R[retrieve once] --> G[generate with citations]
    M -->|agent| A["tool-use loop:<br/>search · read around · list"]
    M -->|auto| R
    G --> C{"refusal or<br/>no cited answer?"}
    C -->|"auto: yes"| A
    C -->|no| O[answer + evidence]
    A --> O
```

- `rag` retrieves once and answers. Fast and cheap.
- `agent` lets the model plan its own searches and read around a hit.
- `auto` answers with `rag` and hands over to the agent only when that
  answer is a refusal, cites nothing or a passage that does not exist, or
  is only a citation number.

[docs/architecture.md](docs/architecture.md) covers ingest, retrieval,
the agent loop, streaming and the evaluation harness.

## Project layout

```
src/cortex/
├── llm/        provider-agnostic client protocol, OpenAI-compatible adapter
├── ingest/     loader, chunker, embedder, vector store
├── rag/        retrievers, generator, query rewriter, citation check
├── agent/      tool registry, tool-use loop, router, run trace
├── eval/       dataset, metrics, pipelines, runner, injection benchmark
├── api/        FastAPI app and static web UI, including the prebuilt inspector
└── mcp_server.py
benchmarks/     the eval set and every saved run
scripts/        ingest, serve, launcher, evaluation, checks
examples/       command-line examples
docs/           architecture, decisions, evaluation, deployment, roadmap
```

## API

| Endpoint | Purpose |
|---|---|
| `POST /ask` · `POST /ask/stream` | Answer a question (`mode`: `auto` · `rag` · `agent`), as JSON or Server-Sent Events |
| `GET /stats` · `GET /documents` | What is indexed |
| `PUT /documents/{name}` · `DELETE /documents/{source}` | Upload and index a document; remove an uploaded one |
| `POST /ingest` · `GET /ingest/{job}` | Index a directory in the background; poll progress |
| `GET /eval/results` | Saved evaluation runs, summarised |

Interactive reference at `/docs` when the server is running.

## MCP server

The same retrieval is available to MCP clients as two tools,
`search_knowledge_base` and `ask_knowledge_base`:

```sh
uv run python scripts/check_mcp.py     # a real stdio round trip
```

Register `uv run --directory <path-to-repo> python scripts/mcp_serve.py`
with your MCP client; a project-scope [`.mcp.json`](.mcp.json) is included.

## Documentation

- [Architecture](docs/architecture.md) — how the parts fit
- [Design decisions](docs/decisions.md) — what was chosen over what, and why
- [Evaluation](docs/evaluation.md) — method, results, limitations
- [Deployment](docs/deployment.md) — local launcher, Docker, Hugging Face Spaces
- [Roadmap](docs/roadmap.md)

## Limitations

- The answering model also grades the 201 answerable questions, which may bias scores.
  The remaining 50 questions use rule-based refusal scoring.
- The agent's final answer is not streamed token by token.
- Reranking adds about nine seconds per query on CPU and is off by default.
- One process only: the index, the rate limits and the job table are local.
- The Docker image and the Hugging Face Space are still untested.

## License

[MIT](LICENSE) for the code. The short quotations in the benchmark come from the
FastAPI and uv documentation and four papers and keep their own terms.
