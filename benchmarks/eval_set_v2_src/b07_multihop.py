# Batch 07 — multi-hop: the answer needs two documents, or two separate
# sections of one long document.
from _q import EN, UV, P, Q

ITEMS = [
    Q(
        "multihop",
        (
            "What is the difference between `fastapi dev` and `fastapi run` in auto-"
            "reload and listening address, and which ASGI server do both use?"
        ),
        (
            "fastapi dev enables auto-reload and listens on 127.0.0.1 (localhost only), "
            "for development. fastapi run disables auto-reload and listens on 0.0.0.0, "
            "all available IP addresses, so it is publicly accessible — for production. "
            "Both run Uvicorn internally."
        ),
        EN("fastapi-cli.md") + EN("deployment/manually.md"),
        [
            (
                "fastapi/en/fastapi-cli.md",
                (
                    "By default, **auto-reload** is enabled, automatically reloading the server "
                    "when you make changes to your code."
                ),
            ),
            (
                "fastapi/en/fastapi-cli.md",
                "By default, **auto-reload** is disabled. It also listens on the IP address `0.0.0.0`",
            ),
            (
                "fastapi/en/deployment/manually.md",
                (
                    "an ASGI server program like **Uvicorn**, this is the one that comes by "
                    "default in the `fastapi` command."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "When FastAPI runs behind a TLS termination proxy, how does the app learn "
            "that the original request used HTTPS, and what must be enabled for it to "
            "trust that?"
        ),
        (
            "The TLS termination proxy decrypts HTTPS and forwards plain HTTP to the app,"
            " adding headers such as X-Forwarded-Proto: https (and X-Forwarded-For / "
            "X-Forwarded-Host). The server only trusts these headers when FastAPI CLI is "
            'started with --forwarded-allow-ips (listing the proxy\'s IPs, or "*").'
        ),
        EN("deployment/https.md") + EN("advanced/behind-a-proxy.md"),
        [
            (
                "fastapi/en/deployment/https.md",
                "sending the **decrypted HTTP requests** to the actual HTTP application",
            ),
            (
                "fastapi/en/advanced/behind-a-proxy.md",
                "**X-Forwarded-Proto**: The original protocol (`https`)",
            ),
            (
                "fastapi/en/advanced/behind-a-proxy.md",
                ("When **FastAPI CLI** is configured with `--forwarded-allow-ips`, it trusts these headers"),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Can a FastAPI endpoint receive an uploaded file together with a JSON body, "
            "and why must uploads be declared with `File`?"
        ),
        (
            "No: you can mix File and Form parameters, but not Body fields expected as "
            "JSON, because the request body is encoded as multipart/form-data instead of "
            "application/json. File must be used explicitly because otherwise the "
            "parameters would be interpreted as query or JSON body parameters."
        ),
        EN("tutorial/request-forms-and-files.md") + EN("tutorial/request-files.md"),
        [
            (
                "fastapi/en/tutorial/request-forms-and-files.md",
                (
                    "but you can't also declare `Body` fields that you expect to receive as JSON,"
                    " as the request will have the body encoded using `multipart/form-data` "
                    "instead of `application/json`."
                ),
            ),
            (
                "fastapi/en/tutorial/request-files.md",
                (
                    "To declare File bodies, you need to use `File`, because otherwise the "
                    "parameters would be interpreted as query parameters or body (JSON) "
                    "parameters."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "How do you declare a FastAPI path parameter `item_id` that must be an "
            "integer of at least 1, and what does the type annotation alone already give "
            "you?"
        ),
        (
            "Annotate it as int and add Path(ge=1), e.g. item_id: Annotated[int, "
            "Path(ge=1)]. The int annotation alone gives automatic conversion/parsing of "
            "the path string and validation that it is an integer (with a clear error "
            'otherwise); ge=1 adds the "greater than or equal to 1" check.'
        ),
        EN("tutorial/path-params.md") + EN("tutorial/path-params-numeric-validations.md"),
        [
            (
                "fastapi/en/tutorial/path-params-numeric-validations.md",
                (
                    'Here, with `ge=1`, `item_id` will need to be an integer number "`g`reater '
                    'than or `e`qual" to `1`.'
                ),
            )
        ],
    ),
    Q(
        "multihop",
        ("How do you run a FastAPI app's lifespan code in tests, and what is lifespan normally used for?"),
        (
            "Use TestClient as a context manager (with TestClient(app) as client:), which"
            " runs the lifespan startup and shutdown. Lifespan holds code that runs once "
            "before the app starts receiving requests and once at shutdown, e.g. creating"
            " a database connection pool or loading a shared ML model."
        ),
        EN("advanced/testing-events.md") + EN("advanced/events.md"),
        [
            (
                "fastapi/en/advanced/testing-events.md",
                (
                    "When you need `lifespan` to run in your tests, you can use the `TestClient` "
                    "with a `with` statement:"
                ),
            ),
            (
                "fastapi/en/advanced/events.md",
                "For example, a database connection pool, or loading a shared machine learning model.",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Why are FastAPI's normal tests written as plain `def`, and what do you use "
            "instead when the test itself must call async functions?"
        ),
        (
            "TestClient lets you call the app synchronously, so tests are plain def "
            "functions and calls use no await, which works with pytest directly. If the "
            "test must await async functions (e.g. an async database), mark it with "
            "@pytest.mark.anyio, make it async, and use httpx's AsyncClient with await."
        ),
        EN("tutorial/testing.md") + EN("advanced/async-tests.md"),
        [
            (
                "fastapi/en/tutorial/testing.md",
                "Notice that the testing functions are normal `def`, not `async def`.",
            ),
            (
                "fastapi/en/advanced/async-tests.md",
                (
                    "The marker `@pytest.mark.anyio` tells pytest that this test function should "
                    "be called asynchronously:"
                ),
            ),
            (
                "fastapi/en/advanced/async-tests.md",
                (
                    "Then we can create an `AsyncClient` with the app, and send async requests to"
                    " it, using `await`."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "How can you declare several FastAPI query parameters with one Pydantic model"
            " and reject requests that send unknown query parameters?"
        ),
        (
            "Declare a Pydantic model and use it as Query() parameter type; FastAPI "
            "extracts each field from the query parameters. Set the model configuration "
            'to forbid extra fields (model_config = {"extra": "forbid"}); a client '
            "sending extra query parameters then gets an error response."
        ),
        EN("tutorial/query-param-models.md") + EN("tutorial/query-params-str-validations.md"),
        [
            (
                "fastapi/en/tutorial/query-param-models.md",
                "You can use Pydantic's model configuration to `forbid` any `extra` fields:",
            ),
            (
                "fastapi/en/tutorial/query-param-models.md",
                (
                    "If a client tries to send some **extra** data in the **query parameters**, "
                    "they will receive an **error** response."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "The FastAPI Docker guide points uv users elsewhere. Where, and what does "
            "that guide recommend to speed up rebuilds of the dependency layer?"
        ),
        (
            "To uv's Docker integration guide. It recommends installing dependencies in a"
            " separate layer with uv sync --locked --no-install-project (the project "
            "changes often, dependencies rarely) and using a Docker cache mount for uv's "
            "cache (--mount=type=cache,target=/root/.cache/uv)."
        ),
        EN("deployment/docker.md") + UV("guides/integration/docker.md"),
        [
            ("fastapi/en/deployment/docker.md", "you can follow their [uv Docker guide]"),
            (
                "uv/guides/integration/docker.md",
                (
                    "`uv sync --no-install-project` will install the dependencies of the project "
                    "but not the project itself."
                ),
            ),
            ("uv/guides/integration/docker.md", "can be used to improve performance across builds:"),
        ],
    ),
    Q(
        "multihop",
        (
            "How can a team keep a requirements.txt in sync with uv.lock automatically on"
            " every commit, and which formats could that export produce?"
        ),
        (
            "Use the official astral-sh/uv-pre-commit hook with id uv-export (uv-lock "
            "keeps uv.lock itself up to date). uv export can output requirements.txt, "
            "pylock.toml (PEP 751) or CycloneDX SBOM."
        ),
        UV("guides/integration/pre-commit.md") + UV("concepts/projects/export.md"),
        [
            (
                "uv/guides/integration/pre-commit.md",
                "To keep a `requirements.txt` file in sync with your `uv.lock` file:",
            ),
            ("uv/concepts/projects/export.md", "uv supports three export formats:"),
        ],
    ),
    Q(
        "multihop",
        (
            'How do you give uv credentials for a private index named "internal-proxy", '
            "and how does uv decide which index to check first?"
        ),
        (
            "Set UV_INDEX_INTERNAL_PROXY_USERNAME and UV_INDEX_INTERNAL_PROXY_PASSWORD "
            "(the index name upper-cased, non-alphanumerics replaced by underscores). "
            "Indexes are consulted in the order they are defined, command-line indexes "
            "before configuration-file ones, with PyPI as the default fallback."
        ),
        UV("concepts/indexes.md"),
        [
            (
                "uv/concepts/indexes.md",
                (
                    "From there, you can set the `UV_INDEX_INTERNAL_PROXY_USERNAME` and "
                    "`UV_INDEX_INTERNAL_PROXY_PASSWORD` environment variables"
                ),
            ),
            ("uv/concepts/indexes.md", "Indexes are prioritized in the order in which they’re defined"),
        ],
    ),
    Q(
        "multihop",
        "Is uv.lock tied to the platform it was created on, and what does uv sync do with it?",
        (
            "No. uv.lock is created with a universal (platform-independent) resolution, "
            "so it is portable across platforms. uv sync installs the locked versions "
            "into the project environment, making it match the lockfile (removing "
            "packages that are not in it by default)."
        ),
        UV("concepts/resolution.md") + UV("concepts/projects/sync.md"),
        [
            (
                "uv/concepts/resolution.md",
                (
                    "uv's lockfile (`uv.lock`) is created with a universal resolution and is "
                    "portable across platforms."
                ),
            ),
            (
                "uv/concepts/projects/sync.md",
                (
                    '`uv sync` performs "exact" syncing by default, which means it will remove '
                    "any packages that are not"
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        ("In GitHub Actions, what are the two ways to get Python for a uv project, and which one is faster?"),
        (
            "Run uv python install after the astral-sh/setup-uv action (respects the "
            "project's pinned Python version), or use GitHub's setup-python action with "
            "python-version-file pointing to the pin. setup-python can be faster because "
            "GitHub caches Python versions alongside the runner."
        ),
        UV("guides/integration/github.md") + UV("concepts/python-versions.md"),
        [
            (
                "uv/guides/integration/github.md",
                "This will respect the Python version pinned in the project.",
            ),
            (
                "uv/guides/integration/github.md",
                "This can be faster, because GitHub caches the Python versions alongside the runner.",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "When FastAPI's virtual-environment guide mentions uv, which command creates "
            "the environment, and how does uv's own environment handling differ from "
            "pip's?"
        ),
        (
            "uv venv creates the environment (at .venv by default). Unlike pip, uv "
            "requires a virtual environment by default, and it automatically finds and "
            "uses the default .venv in later commands."
        ),
        EN("virtual-environments.md") + UV("pip/environments.md"),
        [
            (
                "fastapi/en/virtual-environments.md",
                "installed, you can use it to create a virtual environment.",
            ),
            ("uv/pip/environments.md", "Unlike `pip`, uv requires using a virtual environment by default."),
        ],
    ),
    Q(
        "multihop",
        (
            "After `uv add httpx`, what is written to pyproject.toml, and what happens to"
            " the lockfile and environment the next time you `uv run` something?"
        ),
        (
            "An entry is added to project.dependencies with a lower-bound constraint for "
            "the most recent compatible version (e.g. httpx>=0.27.2). Locking and syncing"
            " are automatic: uv run locks and syncs the project before running the "
            "command. --locked makes uv error instead of updating an outdated lockfile; "
            "--frozen uses the lockfile without checking it."
        ),
        UV("concepts/projects/dependencies.md") + UV("concepts/projects/sync.md"),
        [
            (
                "uv/concepts/projects/dependencies.md",
                (
                    "The dependency will include a constraint, e.g., `>=0.27.2`, for the most "
                    "recent, compatible version"
                ),
            ),
            (
                "uv/concepts/projects/sync.md",
                (
                    "Locking and syncing are _automatic_ in uv. For example, when `uv run` is "
                    "used, the project is locked and synced before invoking the requested "
                    "command."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "According to the Transformer paper, why is self-attention better than "
            "recurrence for learning long-range dependencies, and how did it perform on a"
            " non-translation task?"
        ),
        (
            "Self-attention connects all positions with a constant number of sequential "
            "operations, so the maximum path length between any two positions is short, "
            "which makes long-range dependencies easier to learn than in recurrent layers"
            " (O(n) path). It also generalised to English constituency parsing, where it "
            "performed well."
        ),
        P("attention-is-all-you-need"),
        [
            (
                "papers/attention-is-all-you-need.pdf",
                (
                    "the maximum path length between any two input and output positions in "
                    "networks composed of the"
                ),
            ),
            (
                "papers/attention-is-all-you-need.pdf",
                "other tasks by applying it successfully to English constituency parsing both with",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Which problem of chain-of-thought reasoning does ReAct address, and which "
            "survey quality score measures the same concern in RAG answers?"
        ),
        (
            "ReAct reduces hallucination and error propagation in chain-of-thought "
            "reasoning by grounding reasoning in information retrieved through actions (a"
            " Wikipedia API). The RAG survey's answer faithfulness score measures whether"
            " answers stay true to the retrieved context without contradictions."
        ),
        P("react-reasoning-and-acting") + P("rag-for-llms-survey"),
        [
            (
                "papers/react-reasoning-and-acting.pdf",
                "issues of hallucination and error propagation in chain-of-thought reasoning by",
            ),
            (
                "papers/rag-for-llms-survey.pdf",
                (
                    "Answer Faithfulness ensures that the generated answers remain true to the "
                    "retrieved context"
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "The original RAG paper updates knowledge by swapping the index. Which "
            "property of non-parametric memory makes that possible, and what does the RAG"
            " survey call the stage that RAG paper represents?"
        ),
        (
            "The non-parametric memory (the Wikipedia index) has no trainable parameters,"
            " so it can be replaced at test time to update knowledge, unlike parametric-"
            "only models such as T5 or BART that need retraining. The survey calls this "
            'basic retrieve-then-generate design Naive RAG ("Retrieve-Read").'
        ),
        P("retrieval-augmented-generation") + P("rag-for-llms-survey"),
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                "The non-parametric memory index does not consist of trainable parameters",
            ),
            (
                "papers/rag-for-llms-survey.pdf",
                "generation, which is also characterized as a “Retrieve-Read”",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "If a FastAPI middleware adds an `X-Process-Time` response header, what else "
            "is needed for browser JavaScript on another origin to read it?"
        ),
        (
            "The CORS configuration must expose it: add CORSMiddleware with "
            "expose_headers including X-Process-Time (custom headers can use the X- "
            "prefix). Otherwise browsers do not let cross-origin clients see custom "
            "headers."
        ),
        EN("tutorial/middleware.md") + EN("tutorial/cors.md"),
        [
            (
                "fastapi/en/tutorial/middleware.md",
                (
                    "But if you have custom headers that you want a client in a browser to be "
                    "able to see, you need to add them to your CORS configurations"
                ),
            )
        ],
    ),
    Q(
        "multihop",
        (
            "How do FastAPI's yield dependencies, middleware and background tasks order "
            "themselves around a response?"
        ),
        (
            "Middleware wraps the request and response; the exit code of yield "
            'dependencies (default scope "request") runs after the response is sent and '
            "after the middleware; background tasks run after all the middleware. With "
            'scope="function" a yield dependency closes before the response is sent.'
        ),
        EN("tutorial/middleware.md") + EN("tutorial/dependencies/dependencies-with-yield.md"),
        [
            (
                "fastapi/en/tutorial/middleware.md",
                ("If you have dependencies with `yield`, the exit code will run *after* the middleware."),
            ),
            ("fastapi/en/tutorial/middleware.md", "they will run *after* all the middleware."),
            (
                "fastapi/en/tutorial/dependencies/dependencies-with-yield.md",
                (
                    "Normally the exit code of dependencies with `yield` is executed **after the "
                    "response** is sent to the client."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "How do you make a FastAPI error response use a 404 status code constant "
            "instead of the raw number, and where does that constant come from?"
        ),
        (
            "Raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...); the "
            "status constants are provided as fastapi.status for convenience but come "
            "directly from Starlette (starlette.status)."
        ),
        EN("tutorial/handling-errors.md") + EN("tutorial/path-operation-configuration.md"),
        [
            (
                "fastapi/en/tutorial/path-operation-configuration.md",
                (
                    "**FastAPI** provides the same `starlette.status` as `fastapi.status` just as"
                    " a convenience for you, the developer."
                ),
            )
        ],
    ),
    Q(
        "multihop",
        (
            "Why does FastAPI's docs-UI 'Execute' fail for cookies but work for headers, "
            "given both are declared the same way?"
        ),
        (
            "Both Cookie and Header are sister classes of Query/Path declared the same "
            "way, but the docs UI sends requests with JavaScript, and browsers do not let"
            " JavaScript set cookies, so cookie values are not sent. Header values can be"
            " sent by JavaScript, and Header additionally converts underscores to "
            "hyphens."
        ),
        EN("tutorial/cookie-params.md") + EN("tutorial/header-params.md"),
        [
            (
                "fastapi/en/tutorial/cookie-params.md",
                "because the docs UI works with **JavaScript**, the cookies won't be sent",
            ),
            (
                "fastapi/en/tutorial/header-params.md",
                '`Header` is a "sister" class of `Path`, `Query` and `Cookie`.',
            ),
        ],
    ),
]
