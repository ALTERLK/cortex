# Batch 05 — uv concepts and guides. uv has English docs only, so the
# Chinese questions here are the harder cross-lingual case: no Chinese
# passage exists to match against.
from _q import EN, UV, Q

ITEMS = [
    Q(
        "factual",
        "What is `uvx` in uv?",
        (
            "An alias for `uv tool run` — the two are exactly equivalent. It runs a tool "
            "without installing it, in a temporary virtual environment isolated from the "
            "current project."
        ),
        UV("concepts/tools.md") + UV("guides/tools.md"),
        [
            (
                "uv/concepts/tools.md",
                ("a `uvx` alias is provided for `uv tool run` — the two commands are exactly equivalent."),
            )
        ],
    ),
    Q(
        "factual",
        ("How do you stop uv from falling back to PyPI when you configure your own package index?"),
        (
            "Mark another index as the default with `default = true` in its "
            "[[tool.uv.index]] entry (or use --default-index); PyPI is otherwise the "
            "default index used when a package is not found elsewhere."
        ),
        UV("concepts/indexes.md"),
        [
            (
                "uv/concepts/indexes.md",
                (
                    "To exclude PyPI from the list of indexes, set `default = true` on another "
                    "index entry (or use the `--default-index` command-line option):"
                ),
            )
        ],
    ),
    Q(
        "factual",
        "Do `uv tool` commands read the project's pyproject.toml or uv.toml settings?",
        (
            "No. Tool commands operate at the user level, so local configuration files "
            "are ignored; uv reads only user-level (e.g. ~/.config/uv/uv.toml) and "
            "system-level (e.g. /etc/uv/uv.toml) configuration."
        ),
        UV("concepts/configuration-files.md"),
        [
            (
                "uv/concepts/configuration-files.md",
                (
                    "For `tool` commands, which operate at the user level, local configuration "
                    "files will be ignored."
                ),
            )
        ],
    ),
    Q(
        "factual",
        "Can uv's native build backend, `uv_build`, build a library with C extension modules?",
        (
            "No. The uv build backend currently only supports pure Python code; a library"
            " with extension modules needs an alternative build backend."
        ),
        UV("concepts/build-backend.md"),
        [
            (
                "uv/concepts/build-backend.md",
                "The uv build backend currently **only supports pure Python code**.",
            )
        ],
    ),
    Q(
        "factual",
        "Which output formats does `uv export` support?",
        (
            "Three: requirements.txt (pip-compatible), pylock.toml (the PEP 751 standard "
            "lockfile) and CycloneDX (an SBOM format), chosen with --format."
        ),
        UV("concepts/projects/export.md"),
        [("uv/concepts/projects/export.md", "uv supports three export formats:")],
    ),
    Q(
        "factual",
        (
            "When building a Docker image with uv, how can you cache the dependency "
            "installation separately from the project code?"
        ),
        (
            "Install the dependencies in their own layer with `uv sync --locked --no-"
            "install-project` before copying/installing the project. Dependencies change "
            "rarely while the project changes often, so that layer is reused and builds "
            "are faster."
        ),
        UV("guides/integration/docker.md"),
        [
            (
                "uv/guides/integration/docker.md",
                (
                    "`uv sync --no-install-project` will install the dependencies of the project "
                    "but not the project itself."
                ),
            )
        ],
    ),
    Q(
        "factual",
        (
            "How do you make sure `torch` is installed only from the PyTorch index while "
            "other packages still come from PyPI in uv?"
        ),
        (
            "Define the PyTorch index with `explicit = true` and pin torch to it in "
            "tool.uv.sources. An explicit index is only used for packages explicitly "
            "pinned to it."
        ),
        UV("concepts/indexes.md") + UV("guides/integration/pytorch.md"),
        [
            (
                "uv/concepts/indexes.md",
                (
                    "An index can be marked as `explicit = true` to prevent packages from being "
                    "installed from that index unless explicitly pinned to it."
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "uv 的 workspace 里，各个成员是共用一个锁文件吗？uv lock 和 uv run 的作用范围有什么不同？",
        (
            "是的，每个成员有自己的 pyproject.toml，但整个 works"
            "pace 共用一个 lockfile。uv lock 一次作用于整个 "
            "workspace；uv run 和 uv sync 默认作用于 workspace 根，可以用 --package 指定某个成员。"
        ),
        UV("concepts/projects/workspaces.md"),
        [
            (
                "uv/concepts/projects/workspaces.md",
                (
                    "but the workspace shares a single lockfile, ensuring that the workspace "
                    "operates with a consistent set of dependencies."
                ),
            ),
            (
                "uv/concepts/projects/workspaces.md",
                (
                    "`uv lock` operates on the entire workspace at once, while `uv run` and `uv "
                    "sync` operate on the workspace root by default"
                ),
            ),
        ],
    ),
    Q(
        "crosslingual",
        "uv run 的时候，怎么临时换一个依赖版本，而不改项目配置？",
        (
            "用 --with 选项为这次调用加入依赖，例如 uv run --with httpx==0.26.0 python "
            "...；无论项目本身要求什么版本，这次调用都会使用指定的版本。"
        ),
        UV("concepts/projects/run.md"),
        [
            (
                "uv/concepts/projects/run.md",
                "The `--with` option is used to include a dependency for the invocation",
            ),
            (
                "uv/concepts/projects/run.md",
                "The requested version will be respected regardless of the project's requirements.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "uv 项目的 .venv 目录要提交到 git 吗？为什么 uv 把它放在项目目录里？",
        (
            "不建议提交，uv 会在里面放一个 .gitignore 自动把它排除在 "
            "git 之外。放在项目里（pyproject.toml "
            "旁边）是为了让编辑器容易找到它，从而提供代码补全和类型提示。"
        ),
        UV("concepts/projects/layout.md"),
        [
            (
                "uv/concepts/projects/layout.md",
                "It is stored inside the project to make it easy for editors to find",
            ),
            (
                "uv/concepts/projects/layout.md",
                "it is automatically excluded from `git` with an internal `.gitignore` file.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "uv build 构建出来的文件默认放在哪里？uv 在构建过程中负责什么？",
        (
            "默认放在当前项目的 dist/ 子目录。uv 只是构建前端：决定用哪个 "
            "Python 版本并调用构建后端；包含哪些文件、产物文件名等细节由 "
            "[build-system] 中指定的构建后端决定。"
        ),
        UV("concepts/projects/build.md"),
        [
            ("uv/concepts/projects/build.md", "place the built artifacts in a `dist/` subdirectory:"),
            (
                "uv/concepts/projects/build.md",
                "and only determines the Python version to use and invokes the build backend.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "uv init 默认创建的是应用项目还是库项目？要创建库应该怎么做？",
        (
            "默认创建应用（application）项目，适合 Web 服务、脚本和命"
            "令行工具，包含 pyproject.toml、main.py、READM"
            "E 和 "
            ".python-version；创建库要加 --lib 参数。"
        ),
        UV("concepts/projects/init.md"),
        [
            (
                "uv/concepts/projects/init.md",
                (
                    "By default, uv will create a project for an application. The `--lib` flag "
                    "can be used to create a project for a library instead."
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "在 Docker 里用 uv 时，为什么要把 .venv 加进 .dockerignore？",
        "因为项目的虚拟环境依赖于本地平台，应该在镜像里从头创建；把 .venv "
        "加入 .dockerignore 可以防止它被打进镜像构建上下文。",
        UV("guides/integration/docker.md"),
        [
            (
                "uv/guides/integration/docker.md",
                (
                    "The project virtual environment is dependent on your local platform and "
                    "should be created from scratch in the image."
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "uv pip 会读取 pip.conf 或者 PIP_INDEX_URL 这些 pip 的配置吗？",
        (
            "不会。uv 不读取 pip 专用的配置文件和环境变量（如 pip.con"
            "f、PIP_INDEX_URL），因为那样需要与 pip 做到 bug "
            "级兼容，并被 pip 的格式变化绑定。"
        ),
        UV("pip/compatibility.md"),
        [
            (
                "uv/pip/compatibility.md",
                (
                    "uv does not read configuration files or environment variables that are "
                    "specific to `pip`, like `pip.conf` or `PIP_INDEX_URL`."
                ),
            )
        ],
    ),
    Q(
        "followup",
        "When would I install it instead?",
        (
            "When the tool must be available to other programs on your system — e.g. a "
            "script you don't control needs it, or in a Docker image to make it available"
            " to users. Use uv tool install; the executable goes on the PATH and its "
            "isolated environment is kept."
        ),
        UV("concepts/tools.md"),
        [
            (
                "uv/concepts/tools.md",
                (
                    "Installing the tool is useful if you need the tool to be available to other "
                    "programs on your system"
                ),
            )
        ],
        history=[
            ("user", "How do I run a CLI tool like ruff with uv without installing it?"),
            (
                "assistant",
                (
                    "Use uvx ruff. uvx is an alias for uv tool run, and it runs the tool in a "
                    "temporary, isolated environment."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "如果同时配了好几个索引，它们的优先级怎么排？",
        "按配置里定义的顺序，排在前面的索引先被查询；命令行提供的索引优先于配置文"
        "件里的；PyPI 作为默认索引，只在其他索引都找不到包时使用。",
        UV("concepts/indexes.md"),
        [
            ("uv/concepts/indexes.md", "Indexes are prioritized in the order in which they’re defined"),
            (
                "uv/concepts/indexes.md",
                (
                    "with indexes provided via the command line taking precedence over those in "
                    "the configuration file."
                ),
            ),
        ],
        history=[
            ("user", "uv 怎么加一个 PyTorch 的包索引？"),
            (
                "assistant",
                (
                    "在 pyproject.toml 里加一个 [[tool.uv.index]] 条目，写上 name 和 url，例如 "
                    "https://download.pytorch.org/whl/cpu。"
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "It just printed to the terminal — how do I save it to a file?",
        (
            "By default uv export prints to stdout; add --output-file, e.g. uv export "
            "--format requirements.txt --output-file requirements.txt."
        ),
        UV("concepts/projects/export.md"),
        [
            (
                "uv/concepts/projects/export.md",
                (
                    "By default, `uv export` prints to stdout. Use `--output-file` to write to a "
                    "file for any format:"
                ),
            )
        ],
        history=[
            ("user", "How can I turn my uv.lock into a requirements.txt?"),
            ("assistant", "Run uv export --format requirements.txt."),
        ],
    ),
    Q(
        "followup",
        "那 uv.toml 和写在 pyproject.toml 里有什么区别？",
        (
            "结构完全相同，只是 uv.toml 省略 [tool.uv] 前缀，例如"
            "写 [[index]] 而不是 [[tool.uv.index]]。另外"
            "如果 "
            "pyproject.toml 里没有 [tool.uv] 表，uv 会忽略它并继续向上查找。"
        ),
        UV("concepts/configuration-files.md"),
        [
            (
                "uv/concepts/configuration-files.md",
                (
                    "uv will also search for `uv.toml` files, which follow an identical "
                    "structure, but omit the `[tool.uv]` prefix."
                ),
            )
        ],
        history=[
            ("user", "uv 的项目配置可以写在哪里？"),
            (
                "assistant",
                "写在项目 pyproject.toml 的 [tool.uv] 表里，或"
                "者写在 uv.toml 文件里；uv 会在当前目录或最近的父目录里查找。",
            ),
        ],
    ),
    Q(
        "followup",
        "What if the notebook needs to pip install extra packages?",
        (
            "Create a dedicated kernel for the project: add ipykernel as a development "
            "dependency (uv add --dev ipykernel) and register the project's environment "
            "as a kernel, so packages installed from the notebook go into the project "
            "environment."
        ),
        UV("guides/integration/jupyter.md"),
        [
            (
                "uv/guides/integration/jupyter.md",
                (
                    "If you need to install packages from within the notebook, we recommend "
                    "creating a dedicated kernel for your project."
                ),
            ),
            (
                "uv/guides/integration/jupyter.md",
                "To create a kernel, you'll need to install `ipykernel` as a development dependency:",
            ),
        ],
        history=[
            ("user", "How do I use Jupyter with my uv project?"),
            (
                "assistant",
                (
                    "Run uv run --with jupyter jupyter lab; the notebook can then import your "
                    "project's modules and dependencies from the project environment."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "And if my tool is pytest, which needs my project installed?",
        (
            "Use uv run instead of uvx. uvx runs the tool in an environment isolated from"
            " your project, so a tool that needs the project installed, like pytest or "
            "mypy, should be run with uv run."
        ),
        UV("guides/tools.md"),
        [
            (
                "uv/guides/tools.md",
                "you'll want to use [`uv run`](./projects.md#running-commands) instead of `uvx`.",
            )
        ],
        history=[
            ("user", "How do I run a tool once with uv without installing it?"),
            (
                "assistant",
                (
                    "Use uvx followed by the tool name, e.g. uvx ruff. It installs the tool into "
                    "a temporary, isolated environment."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "In a uv workspace, which configuration does uv read — the root's or each "
            "member's — and why does that follow from how workspaces are locked?"
        ),
        (
            "uv starts its configuration search at the workspace root and ignores "
            "configuration in workspace members. Because the workspace shares a single "
            "lockfile and is locked as one unit, the configuration is shared across all "
            "members."
        ),
        UV("concepts/configuration-files.md") + UV("concepts/projects/workspaces.md"),
        [
            (
                "uv/concepts/configuration-files.md",
                (
                    "In workspaces, uv will begin its search at the workspace root, ignoring any "
                    "configuration defined in workspace members."
                ),
            ),
            ("uv/concepts/projects/workspaces.md", "but the workspace shares a single lockfile"),
        ],
    ),
    Q(
        "multihop",
        (
            "What does `uv build` do itself and what does it leave to the build backend, "
            "and what is the limitation of uv's own backend?"
        ),
        (
            "uv build acts as a build frontend: it picks the Python version and invokes "
            "the backend declared in [build-system]; the backend decides the included "
            "files and distribution names. uv's own backend, uv_build, only supports pure"
            " Python code, so extension modules need another backend."
        ),
        UV("concepts/projects/build.md") + UV("concepts/build-backend.md"),
        [
            (
                "uv/concepts/projects/build.md",
                "and only determines the Python version to use and invokes the build backend.",
            ),
            (
                "uv/concepts/build-backend.md",
                "The uv build backend currently **only supports pure Python code**.",
            ),
        ],
    ),
    Q(
        "multihop",
        ("How do you migrate the FastAPI 'bigger applications' example to uv and start its dev server?"),
        (
            "In the project directory run uv init --app, then uv add fastapi --extra "
            "standard, and start the server with uv run fastapi dev (uv runs it inside "
            "the project environment)."
        ),
        UV("guides/integration/fastapi.md") + EN("tutorial/bigger-applications.md"),
        [
            (
                "uv/guides/integration/fastapi.md",
                "To use uv with this application, inside the `project` directory run:",
            ),
            ("uv/guides/integration/fastapi.md", "Then, add a dependency on FastAPI:"),
        ],
    ),
    Q(
        "multihop",
        (
            "Why does PyTorch need special index configuration in uv, and which index "
            "option keeps other packages from being pulled from the PyTorch index?"
        ),
        (
            "Many PyTorch wheels are hosted on a dedicated index rather than PyPI, and "
            "each accelerator build (e.g. +cpu, +cu130) is published on a different "
            "index. Marking the PyTorch index explicit = true means only packages "
            "explicitly pinned to it (via tool.uv.sources) are installed from it."
        ),
        UV("guides/integration/pytorch.md") + UV("concepts/indexes.md"),
        [
            (
                "uv/guides/integration/pytorch.md",
                (
                    "Many PyTorch wheels are hosted on a dedicated index, rather than the Python "
                    "Package Index (PyPI)."
                ),
            ),
            (
                "uv/concepts/indexes.md",
                (
                    "An index can be marked as `explicit = true` to prevent packages from being "
                    "installed from that index unless explicitly pinned to it."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Before publishing a package built with uv, why should you run `uv build "
            "--no-sources`, and what does tool.uv.sources normally do?"
        ),
        (
            "tool.uv.sources gives alternative sources for dependencies during "
            "development (e.g. local paths or Git). uv build respects them by default, so"
            " building with --no-sources checks that the package builds correctly when "
            "those development-only sources are not available, as for other build tools."
        ),
        UV("guides/package.md") + UV("concepts/projects/dependencies.md"),
        [
            (
                "uv/guides/package.md",
                (
                    "running `uv build --no-sources` to ensure that the package builds correctly "
                    "when `tool.uv.sources`"
                ),
            ),
            (
                "uv/concepts/projects/dependencies.md",
                "Alternative sources for dependencies during development.",
            ),
        ],
    ),
]
