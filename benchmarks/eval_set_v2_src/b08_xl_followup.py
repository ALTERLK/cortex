# Batch 08 — remaining cross-lingual and follow-up questions.
from _q import EN, EZ, UV, P, Q

ITEMS = [
    Q(
        "crosslingual",
        "操作系统的 PATH 环境变量是做什么用的？不同系统里用什么分隔目录？",
        (
            "PATH 用来让操作系统找到要运行的程序：在终端输入命令时，系统会依次在"
            " PATH 列出的各个目录里查找该程序。它是一个由目录组成的长字符串，L"
            "inux"
            " 和 macOS 用冒号 : 分隔，Windows 用分号 ; 分隔。"
        ),
        EZ("environment-variables.md"),
        [
            (
                "fastapi/en/environment-variables.md",
                ("that is used by the operating systems (Linux, macOS, Windows) to find programs to run."),
            ),
            (
                "fastapi/en/environment-variables.md",
                "separated by a colon `:` on Linux and macOS, and by a semicolon `;` on Windows.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI、Starlette 和 Uvicorn 三者是什么关系？",
        (
            "Uvicorn 是 ASGI 服务器；Starlette 是运行在 Uvicorn 上的 Web 微框架；FastAPI 基于 "
            "Starlette，是增加了数据校验等功能的 API 框架。三者依次叠加"
            "，FastAPI 的性能上限取决于底下的 Starlette 和 "
            "Uvicorn。"
        ),
        EZ("benchmarks.md"),
        [
            ("fastapi/en/benchmarks.md", "**Starlette**: (uses Uvicorn) a web microframework"),
            (
                "fastapi/en/benchmarks.md",
                (
                    "**FastAPI**: (uses Starlette) an API microframework with several additional "
                    "features for building APIs"
                ),
            ),
        ],
    ),
    Q(
        "crosslingual",
        "用 uv python install 装完 Python 后，为什么终端里只有 python3.13 而没有 python 命令？",
        (
            "uv 默认只安装带版本号的可执行文件；要同时安装 python 和 py"
            "thon3 可执行文件，需要加上实验性的 --default 选项：uv"
            " "
            "python install --default。"
        ),
        UV("guides/install-python.md"),
        [
            (
                "uv/guides/install-python.md",
                (
                    "uv only installs a _versioned_ executable by default. To install `python` "
                    "and `python3` executables, include the experimental `--default` option:"
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "uv sync 和 uv run 同步环境的方式有什么不同？",
        (
            "uv sync 默认做“精确”同步，会删除锁文件里没有的多余包（用 --inexact 保留）；uv run "
            "默认做“非精确”同步，只保证需要的包都装好，不删除多余的包（用 --exact 开启精确同步）。"
        ),
        UV("concepts/projects/sync.md"),
        [
            (
                "uv/concepts/projects/sync.md",
                (
                    '`uv sync` performs "exact" syncing by default, which means it will remove '
                    "any packages that are not"
                ),
            ),
            ("uv/concepts/projects/sync.md", 'In contrast, `uv run` uses "inexact" syncing by default'),
        ],
    ),
    Q(
        "crosslingual",
        "uv pip compile 默认会把锁定结果写进文件吗？",
        (
            "不会，默认只把结果显示出来；需要用 --output-file / -o"
            " 参数写入文件，例如 uv pip compile pyproject."
            "toml"
            " -o requirements.txt。"
        ),
        UV("pip/compile.md"),
        [
            (
                "uv/pip/compile.md",
                (
                    "Note by default the `uv pip compile` output is just displayed and `--output-"
                    "file` / `-o` argument is needed to write to a file."
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 里路径操作函数参数的声明顺序重要吗？",
        (
            "对 FastAPI 不重要，它按参数的名字、类型和默认值声明（Query"
            "、Path 等）来识别，不关心顺序。只是 Python "
            "本身要求没有默认值的参数放在有默认值的参数前面；用 Annotated 就不会有这个问题。"
        ),
        EZ("tutorial/path-params-numeric-validations.md"),
        [
            (
                "fastapi/en/tutorial/path-params-numeric-validations.md",
                (
                    "It will detect the parameters by their names, types and default declarations"
                    " (`Query`, `Path`, etc), it doesn't care about the order."
                ),
            ),
            (
                "fastapi/en/tutorial/path-params-numeric-validations.md",
                "But keep in mind that if you use `Annotated`, you won't have this problem",
            ),
        ],
    ),
    Q(
        "followup",
        "Can I also require it to match a regular expression?",
        (
            "Yes. Query accepts a `pattern` argument with a regular expression the value "
            'must match, e.g. Query(max_length=50, pattern="^fixedquery$").'
        ),
        EN("tutorial/query-params-str-validations.md"),
        [("fastapi/en/tutorial/query-params-str-validations.md", "`pattern` that the parameter sh")],
        history=[
            ("user", "How do I limit a FastAPI query parameter q to at most 50 characters?"),
            ("assistant", "Use q: Annotated[str | None, Query(max_length=50)] = None."),
        ],
    ),
    Q(
        "followup",
        "那怎么创建一个？",
        (
            "在 pyproject.toml 里加一个 tool.uv.worksp"
            "ace 表（用 members 列出成员），它会隐式地以该包为根创建 "
            "workspace。另外，在已有的包里运行 uv init 默认会把新建"
            "的项目加为成员，必要时自动在根目录创建 tool.uv.workspac"
            "e 表。"
        ),
        UV("concepts/projects/workspaces.md"),
        [
            (
                "uv/concepts/projects/workspaces.md",
                (
                    "To create a workspace, add a `tool.uv.workspace` table to a "
                    "`pyproject.toml`, which will implicitly create a workspace rooted at that "
                    "package."
                ),
            ),
            (
                "uv/concepts/projects/workspaces.md",
                (
                    "By default, running `uv init` inside an existing package will add the newly "
                    "created member to the workspace"
                ),
            ),
        ],
        history=[
            ("user", "uv 的 workspace 是什么？"),
            (
                "assistant",
                (
                    "受 Rust 的 Cargo 启发，workspace 是一组一起管理的"
                    "包（workspace members），每个包有自己的 "
                    "pyproject.toml，但共用一个锁文件。"
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "What if there's already a pyproject.toml in that directory?",
        (
            "uv init exits with an error: if the target directory already contains a "
            "project (a pyproject.toml), uv will not create a new one there."
        ),
        UV("concepts/projects/init.md"),
        [
            (
                "uv/concepts/projects/init.md",
                (
                    "If there's already a project in the target directory, i.e., if there's a "
                    "`pyproject.toml`, uv will exit with an error."
                ),
            )
        ],
        history=[
            ("user", "What does uv init create by default?"),
            (
                "assistant",
                (
                    "An application project in the current directory: a pyproject.toml, a "
                    "main.py, a README and a .python-version file."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "上生产环境也可以用它吗？",
        "不应该。生产环境用 fastapi run：它默认关闭自动重载（自动重载"
        "耗资源、也没那么稳定，只适合开发），并监听 0.0.0.0，所有可用 I"
        "P 都能访问。",
        EZ("fastapi-cli.md"),
        [
            (
                "fastapi/en/fastapi-cli.md",
                "This is resource-intensive and could be less stable than when it's disabled.",
            ),
            (
                "fastapi/en/fastapi-cli.md",
                "By default, **auto-reload** is disabled. It also listens on the IP address `0.0.0.0`",
            ),
        ],
        history=[
            ("user", "开发时怎么启动 FastAPI？"),
            (
                "assistant",
                "用 fastapi dev main.py，它会启动开发服务器，默认开启"
                "自动重载，地址是 http://127.0.0.1:8000。",
            ),
        ],
    ),
    Q(
        "followup",
        "My FastAPI version is old and that gives errors — which version do I need?",
        (
            "Annotated support was added (and recommended) in FastAPI 0.95.0; the docs "
            "say to upgrade to at least 0.95.1 before using Annotated."
        ),
        EN("tutorial/query-params-str-validations.md") + EN("tutorial/path-params-numeric-validations.md"),
        [
            (
                "fastapi/en/tutorial/query-params-str-validations.md",
                ("FastAPI added support for `Annotated` (and started recommending it) in version 0.95.0."),
            ),
            (
                "fastapi/en/tutorial/query-params-str-validations.md",
                "to at least 0.95.1 before using `Annotated`.",
            ),
        ],
        history=[
            ("user", "How do I add validation metadata to a FastAPI query parameter?"),
            (
                "assistant",
                (
                    "Import Annotated from typing and Query from fastapi, then declare q: "
                    "Annotated[str | None, Query(max_length=50)] = None."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "warmup_steps 设的是多少？",
        "warmup_steps = 4000。",
        P("attention-is-all-you-need"),
        [("papers/attention-is-all-you-need.pdf", "warmup_steps = 4000.")],
        history=[
            ("user", "Transformer 论文里学习率是怎么调度的？"),
            (
                "assistant",
                "使用 Adam 优化器，学习率在前 warmup_steps 步线性增加，之后按步数的平方根倒数衰减。",
            ),
        ],
    ),
    Q(
        "followup",
        "Are those trainable?",
        (
            "No. The non-parametric memory index has no trainable parameters; it consists"
            " of the 21M dense document vectors, which is also why the index can be "
            "swapped to update knowledge."
        ),
        P("retrieval-augmented-generation"),
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                (
                    "The non-parametric memory index does not consist of trainable parameters, "
                    "but does consists of 21M"
                ),
            )
        ],
        history=[
            ("user", "How large was the retrieval index in the original RAG paper?"),
            (
                "assistant",
                ("About 21 million documents: the December 2018 Wikipedia dump split into 100-word chunks."),
            ),
        ],
    ),
    Q(
        "followup",
        "那换成 GPT-3 效果怎么样？",
        "论文附录 A.1 给出了部分 GPT-3 的结果，GPT-3 的表现超过了 PaLM-540B。",
        P("react-reasoning-and-acting"),
        [("papers/react-reasoning-and-acting.pdf", "results in Appendix A.1, which outperforms PaLM-540B.")],
        history=[
            ("user", "ReAct 论文主要用的是哪个大模型？"),
            ("assistant", "主要用 PaLM-540B，通过少量上下文示例（few-shot）来提示。"),
        ],
    ),
    Q(
        "followup",
        "So what does the survey suggest doing about it?",
        (
            "Further process the retrieved content before generation (context curation): "
            "rerank chunks so the most relevant come first, and compress or filter the "
            "context to remove redundant information, so the model is not given an overly"
            " long context."
        ),
        P("rag-for-llms-survey"),
        [
            (
                "papers/rag-for-llms-survey.pdf",
                ("Therefore, in the RAG system, we typically need to further process the retrieved content."),
            ),
            (
                "papers/rag-for-llms-survey.pdf",
                (
                    "Reranking fundamentally reorders document chunks to highlight the most "
                    "pertinent results first"
                ),
            ),
        ],
        history=[
            ("user", "What is the 'lost in the middle' problem mentioned in the RAG survey?"),
            (
                "assistant",
                (
                    "With long contexts, LLMs tend to focus on the beginning and end of the text "
                    "and neglect the middle."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "这两种有什么区别，分别适合什么场景？",
        "distroless 镜像里只有 uv 的二进制文件，适合在自己的镜像构"
        "建中把 uv 拷贝进去；派生镜像包含一个预装了 uv 的操作系统，适合直"
        "接在容器里使用 uv。",
        UV("guides/integration/docker.md"),
        [
            (
                "uv/guides/integration/docker.md",
                (
                    "The distroless images do not contain anything but the uv binaries. In "
                    "contrast, the derived images include an operating system with uv pre-"
                    "installed."
                ),
            )
        ],
        history=[
            ("user", "uv 官方提供哪些 Docker 镜像？"),
            ("assistant", "有两类：distroless 镜像，以及基于 debian、alpine 等常见基础镜像的派生镜像。"),
        ],
    ),
    Q(
        "followup",
        "And how do I upload it to PyPI?",
        (
            "Use uv publish, which uploads the built distributions to a registry such as "
            "PyPI. Before publishing it's recommended to build with uv build --no-sources"
            " to make sure the package builds without tool.uv.sources."
        ),
        UV("guides/package.md"),
        [("uv/guides/package.md", "uploading them to a registry with `uv publish`.")],
        history=[
            ("user", "How do I build my Python package with uv?"),
            (
                "assistant",
                (
                    "Run uv build. It builds a source distribution and a wheel and puts them in "
                    "the dist/ directory."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "环境变量读出来都是字符串，那类型转换怎么办？",
        (
            "环境变量只能存文本，Python 读到的都是 str，转换和校验本来要在"
            "代码里做；用 pydantic-settings 的 BaseSetti"
            "ngs "
            "时，它会按 Settings 类里声明的类型自动转换和校验这些值。"
        ),
        EZ("advanced/settings.md"),
        [
            (
                "fastapi/en/advanced/settings.md",
                (
                    "That means that any value read in Python from an environment variable will "
                    "be a `str`, and any conversion to a different type or any validation has to "
                    "be done in code."
                ),
            )
        ],
        history=[
            ("user", "FastAPI 怎么从环境变量读取配置？"),
            (
                "assistant",
                "安装 pydantic-settings，定义一个继承 BaseSett"
                "ings 的 Settings 类，字段值会从同名环境变量读取。",
            ),
        ],
    ),
    Q(
        "followup",
        "Is that version the OpenAPI version?",
        (
            "No. The version parameter is the version of your own application/API, e.g. "
            "2.5.0, not the version of OpenAPI."
        ),
        EN("tutorial/metadata.md"),
        [("fastapi/en/tutorial/metadata.md", "This is the version of your own application, not")],
        history=[
            ("user", "How do I set the title and version shown in my FastAPI docs?"),
            ("assistant", 'Pass them when creating the app: FastAPI(title="My API", version="2.5.0").'),
        ],
    ),
    Q(
        "followup",
        "那 datetime 在请求和响应里是什么格式？",
        "表示为 ISO 8601 格式的字符串，例如 2008-09-15T15:53:00+05:00。",
        EZ("tutorial/extra-data-types.md"),
        [
            (
                "fastapi/en/tutorial/extra-data-types.md",
                (
                    "In requests and responses will be represented as a `str` in ISO 8601 format,"
                    " like: `2008-09-15T15:53:00+05:00`."
                ),
            )
        ],
        history=[
            ("user", "FastAPI 能直接用 UUID 和 datetime 这类类型做参数吗？"),
            (
                "assistant",
                "可以，UUID、datetime.datetime、date、time、timedelta 等都支持，并且同样有数据转换和校验。",
            ),
        ],
    ),
    Q(
        "followup",
        "In a big app, how do I avoid typos across all those tag strings?",
        (
            "Store the tags in an Enum and use its members as tags; FastAPI supports Enum"
            " tags the same way as plain strings."
        ),
        EN("tutorial/path-operation-configuration.md"),
        [
            (
                "fastapi/en/tutorial/path-operation-configuration.md",
                "In these cases, it could make sense to store the tags in an `Enum`.",
            )
        ],
        history=[
            ("user", "How do I group endpoints in FastAPI's automatic docs?"),
            (
                "assistant",
                ('Pass tags to the path operation decorator, e.g. @app.get("/items/", tags=["items"]).'),
            ),
        ],
    ),
    Q(
        "followup",
        "Why does the tutorial also define HeroPublic and HeroCreate?",
        (
            "HeroPublic is the data model returned to API clients; it has HeroBase's "
            "fields so it never includes secret_name. HeroCreate validates data sent by "
            "clients when creating a hero and does include secret_name, which is stored "
            "but never returned."
        ),
        EN("tutorial/sql-databases.md"),
        [
            (
                "fastapi/en/tutorial/sql-databases.md",
                "It has the same fields as `HeroBase`, so it won't include `secret_name`.",
            ),
            (
                "fastapi/en/tutorial/sql-databases.md",
                (
                    "Now we create a `HeroCreate` model, this is the one that will **validate** "
                    "the data from the clients."
                ),
            ),
        ],
        history=[
            ("user", "In FastAPI's SQL tutorial, what is the Hero class?"),
            (
                "assistant",
                (
                    "Hero is the table model, a SQLModel class with table=True that maps to the "
                    "database table."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "客户端断开连接的时候会发生什么？",
        (
            "await websocket.receive_text() 会抛出 WebSocketDisconnect "
            "异常，可以捕获它来处理断开（例如在聊天示例里通知其他客户端某人离开了）。"
        ),
        EZ("advanced/websockets.md"),
        [
            (
                "fastapi/en/advanced/websockets.md",
                (
                    "When a WebSocket connection is closed, the `await websocket.receive_text()` "
                    "will raise a `WebSocketDisconnect` exception"
                ),
            )
        ],
        history=[
            ("user", "FastAPI 的 WebSocket 接口怎么循环接收消息？"),
            (
                "assistant",
                (
                    "在 while True 循环里 await websocket.receive_text() 接收消息，再用 await "
                    "websocket.send_text() 回复。"
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "Will that move it to a new major version if one is out?",
        (
            "No. uv tool upgrade respects the version constraints given at install time —"
            " e.g. installed with ruff>=0.3,<0.4 it upgrades only to the latest version "
            "in that range. To change the constraints, reinstall with uv tool install."
        ),
        UV("guides/tools.md"),
        [
            (
                "uv/guides/tools.md",
                ("Tool upgrades will respect the version constraints provided when installing the tool."),
            )
        ],
        history=[
            ("user", "I installed ruff with uv tool install ruff>=0.3,<0.4. How do I upgrade it?"),
            ("assistant", "Run uv tool upgrade ruff."),
        ],
    ),
]

ITEMS.append(
    Q(
        "followup",
        "Why do its version numbers look like 2.11.0+cpu?",
        (
            "PyTorch publishes a distinct build per accelerator (CPU-only, CUDA…) and, "
            "since there is no standard way to specify accelerators, encodes it in the "
            "local version specifier — e.g. 2.11.0+cpu or 2.11.0+cu130. Each "
            "accelerator's builds are published on a different index."
        ),
        UV("guides/integration/pytorch.md"),
        [("uv/guides/integration/pytorch.md", "PyTorch encodes them in the local version specifier.")],
        history=[
            ("user", "How do I install PyTorch in a uv project?"),
            (
                "assistant",
                (
                    "Many PyTorch wheels live on PyTorch's own index, so you add that index with "
                    "[[tool.uv.index]] and pin torch to it in tool.uv.sources."
                ),
            ),
        ],
    )
)
