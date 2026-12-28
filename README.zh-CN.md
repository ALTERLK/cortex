# Cortex

[![CI](https://github.com/ALTERLK/cortex/actions/workflows/ci.yml/badge.svg)](https://github.com/ALTERLK/cortex/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](pyproject.toml)

[English](README.md) · **简体中文**

Cortex 用你自己的文档回答问题，并列出每个回答依据的原文、原文在各检索步骤中的排名和这次回答的成本。检索、Agent 循环和评测框架都是项目自己的代码，没有使用现成的 RAG 或 Agent 框架。

[检索实验室](https://alterlk.github.io/cortex/)可以在浏览器里回放 251 道评测题，逐步对比每一步排在最前的文档。例如[这道追问](https://alterlk.github.io/cortex/#q=u044&stage=1)只用向量检索时，前五条结果里没有标注的那篇指南；[加入重排和问题改写](https://alterlk.github.io/cortex/#q=u044&stage=4)后，它排到了第一。[下一题](https://alterlk.github.io/cortex/#q=u045&stage=4)恰好相反，改写后反而没找到。另外还有[问答回放](https://alterlk.github.io/cortex/chat.html)和[评测结果](https://alterlk.github.io/cortex/eval.html)。想用自己的文件提问，请[在本地运行](#快速开始)。

[![提问并查看答案背后的依据](docs/assets/demo.gif)](https://alterlk.github.io/cortex/chat.html)

<sub>完整的两分钟演示视频见
[最新 Release](https://github.com/ALTERLK/cortex/releases/latest) 的附件。</sub>

## 功能

- **带引用的回答。** 点击引用可查看原文。回答没有引用，或引用编号找不到对应来源时，Cortex 会标出来。
- **混合检索。** 向量检索（BGE-M3）与手写 BM25 用倒数排名融合（RRF），可选交叉编码器重排，
  追问会先改写成完整查询。支持用中文提问英文文档。
- **会自己检索的 Agent。** 手写的工具调用循环：工具注册表、跨多次检索保持稳定的引用编号、
  token 预算，以及对旧工具结果的上下文压缩。
- **检索调试面板（React + TypeScript）。** 点击引用编号，即可在「来源」中定位原文，
  对比向量检索和关键词检索的排名，查看融合得分和重排得分。
  切换到「链路」，可以查看查询改写、各步骤耗时、模型调用次数、Token 用量和预估费用。
- **评测框架。** 对检索、回答正确性、拒答和引用分别打分，并记录每道题的 token、耗时和成本。
- **本地运行。** 向量化和检索都在本机完成；唯一的网络依赖是 LLM，
  可接入任何兼容 OpenAI 接口的服务。

## 实测结果

评测集有 251 道题，共五类，对应 360 篇文档。回答和打分使用
`claude-haiku-5-5`。表中方括号为 95% 置信区间。见[评测方法](docs/evaluation.md)
和[完整区间](benchmarks/results/ci/v2.json)。

**检索消融**

| 配置 | Hit-rate@5 | MRR | 正确性 |
| --- | --- | --- | --- |
| 向量检索（BGE-M3） | 78.1% [72.6%, 83.6%] | 0.618 [0.561, 0.674] | 3.69 [3.51, 3.85] |
| + 混合检索（BM25 + RRF） | 83.6% [78.6%, 88.6%] | 0.687 [0.633, 0.741] | 3.81 [3.65, 3.97] |
| + 交叉编码器重排 | 89.1% [85.1%, 93.0%] | 0.696 [0.645, 0.745] | 4.09 [3.94, 4.24] |
| + 查询改写 | 94.5% [91.0%, 97.5%] | 0.727 [0.679, 0.773] | 4.07 [3.92, 4.22] |

**回答模式**

| 模式 | 正确性 | 多跳题 | 每千题成本 | 延迟 | 交给 Agent 的比例 |
| --- | --- | --- | --- | --- | --- |
| RAG，5 段 | 3.97 [3.81, 4.12] | 2.68 [2.30, 3.06] | $0.32 [$0.30, $0.33] | 4.4 s [4.0 s, 4.7 s] | 0.0% [0.0%, 0.0%] |
| RAG，10 段 | 4.22 [4.06, 4.36] | 3.32 [2.92, 3.70] | $0.43 [$0.41, $0.44] | 4.1 s [3.9 s, 4.3 s] | 0.0% [0.0%, 0.0%] |
| Agent | 4.64 [4.53, 4.74] | 4.60 [4.38, 4.78] | $0.87 [$0.82, $0.93] | 7.0 s [6.6 s, 7.4 s] | 100.0% [100.0%, 100.0%] |
| Auto — 失败时升级 | 4.39 [4.26, 4.52] | 3.90 [3.58, 4.20] | $0.54 [$0.48, $0.60] | 6.8 s [6.4 s, 7.2 s] | 31.1% [27.5%, 35.1%] |
| Auto — 先分类 | 4.20 [4.05, 4.34] | 3.62 [3.24, 3.96] | $0.48 [$0.43, $0.53] | 8.8 s [8.4 s, 9.2 s] | 13.1% [9.6%, 17.1%] |

- 仅将未解决的问题交给 Agent，比全部使用 Agent 的预估模型费用低 **38%**，平均正确性评分从 4.64 降至 4.39（满分 5 分）。
- 在 201 道可回答题上，从向量检索到查询改写，Hit-rate@5 为 **78.1% → 94.5%**。
  同题配对差值为 +16.42 [+10.95, +21.89] 个百分点。
- 50 道追问题中，重排组和改写组的命中率为 **74.0% → 96.0%**。
  同题配对差值为 +22.00 [+10.00, +36.00] 个百分点。
- RAG 5 段和 Agent 的多跳正确性为 **2.68 → 4.60**。同题配对差值为
  +1.92 [+1.52, +2.32] 分，Agent 估算成本为 RAG 5 段的 2.75 倍。
- 以 RAG 5 段为基准，RAG 10 段的整体正确性增加
  +0.25 [+0.12, +0.38] 分，Auto 先分类增加 +0.23 [+0.10, +0.36] 分。

![评测看板](docs/assets/eval.png)

## 快速开始

需要 Python 3.12+ 和 [uv](https://docs.astral.sh/uv/)。

```sh
uv sync                                   # 安装依赖
cp .env.example .env                      # 填写 LLM_API_KEY、LLM_BASE_URL、LLM_MODEL
uv run python scripts/fetch_corpus.py     # 可选：获取 360 篇演示语料
uv run python scripts/ingest.py corpus    # 构建索引（首次会下载 BGE-M3，约 2.3 GB）
```

然后在 Windows 上启动：

```powershell
.\start.bat
```

macOS 和 Linux 用：

```sh
./start.sh
```

启动器会依次检查密钥、索引、模型缓存和 LLM 服务是否可用，自动选择空闲端口并打开浏览器。
不想下载语料的话，可以只索引示例文档：`uv run python scripts/ingest.py examples`。

测试完全离线、不需要 API key：`uv run pytest`。

![依据面板：列出每个段落的向量检索排名、关键词排名和融合得分](docs/assets/evidence.png)

### 开发检索调试面板

仓库已包含打包好的面板，日常运行 Cortex 无需安装 Node.js 或构建前端。
如需修改面板，请编辑 [frontend/inspector.tsx](frontend/inspector.tsx)。
安装 Node.js 22 和 Chrome 后，从仓库根目录执行以下命令。

```sh
cd frontend
npm ci
npm test
```

测试命令会先检查 TypeScript 类型，用 esbuild 打包，再通过无头 Chrome 打开聊天页。
Playwright 模拟延迟返回的流式响应，验证面板刷新、引用跳转、耗时瀑布图和语言切换，
无需 API 密钥。单独构建面板的方法见[前端开发说明](frontend/README.md)。

## 工作原理

```mermaid
flowchart LR
    Q[问题] --> M{模式}
    M -->|rag| R[检索一次] --> G[生成带引用的回答]
    M -->|agent| A["工具调用循环：<br/>检索 · 阅读上下文 · 列出文档"]
    M -->|auto| R
    G --> C{"拒答，或<br/>没有带引用的回答？"}
    C -->|"auto：是"| A
    C -->|否| O[回答 + 依据]
    A --> O
```

- `rag`：检索一次后直接作答，最快最省。
- `agent`：由模型自己规划多次检索，并可以阅读命中段落的上下文。
- `auto`：先用 `rag` 作答，只有当回答是拒答、没有引用、引用了不存在的段落，或只有一个引用编号时，才交给 Agent。

入库、检索、Agent 循环、流式输出和评测框架的细节见 [docs/architecture.md](docs/architecture.md)。

## 项目结构

```
src/cortex/
├── llm/        与厂商无关的客户端协议、OpenAI 兼容适配器
├── ingest/     加载、切块、向量化、向量库
├── rag/        检索器、生成器、查询改写、引用校验
├── agent/      工具注册表、工具调用循环、路由、运行链路
├── eval/       数据集、指标、链路抽象、运行器、提示注入评测
├── api/        FastAPI 应用与静态 Web 界面，包含已打包的检索调试面板
└── mcp_server.py
benchmarks/     评测集与每一次保存的评测结果
scripts/        入库、启动、一键启动器、评测、自检
examples/       命令行示例
docs/           架构、设计决策、评测、部署、路线图
```

## API

| 接口 | 用途 |
|---|---|
| `POST /ask` · `POST /ask/stream` | 回答问题（`mode`：`auto` · `rag` · `agent`），返回 JSON 或 SSE 流 |
| `GET /stats` · `GET /documents` | 查看已索引的内容 |
| `PUT /documents/{name}` · `DELETE /documents/{source}` | 上传并索引文档；删除已上传的文档 |
| `POST /ingest` · `GET /ingest/{job}` | 后台索引一个目录；轮询进度 |
| `GET /eval/results` | 已保存评测结果的汇总 |

服务启动后可在 `/docs` 查看交互式接口文档。

## MCP 服务

同样的检索能力以两个 MCP 工具的形式提供：`search_knowledge_base` 和 `ask_knowledge_base`。

```sh
uv run python scripts/check_mcp.py     # 一次真实的 stdio 往返测试
```

在你的 MCP 客户端中注册 `uv run --directory <仓库路径> python scripts/mcp_serve.py`；
仓库内附带项目级的 [`.mcp.json`](.mcp.json)。

## 文档

- [架构](docs/architecture.md) — 各部分如何配合
- [设计决策](docs/decisions.md) — 选了什么、放弃了什么、为什么
- [评测](docs/evaluation.md) — 方法、结果与局限
- [部署](docs/deployment.md) — 本地启动器、Docker、Hugging Face Spaces
- [路线图](docs/roadmap.md)

（`docs/` 下的文档为英文。）

## 局限

- 201 道可回答题由生成答案的同一个模型评分，可能存在偏差。其余 50 道题通过规则判断拒答是否正确。
- Agent 的最终回答不是逐字流式输出的。
- 重排在 CPU 上每次查询约增加 9 秒，默认关闭。
- 仅支持单进程：索引、限流计数和任务表都在本地。
- Docker 镜像和 Hugging Face Space 尚未经过实际测试。

## 许可证

代码使用 [MIT 许可证](LICENSE)。评测集里的短引文来自 FastAPI 和 uv 的文档以及四篇论文，沿用各自的许可条款。
