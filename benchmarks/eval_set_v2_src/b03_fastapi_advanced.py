# Batch 03 — FastAPI advanced user guide.
from _q import EN, EZ, Q

ITEMS = [
    Q(
        "factual",
        (
            "If a FastAPI app is created with a `lifespan` parameter, are its `startup` "
            "and `shutdown` event handlers still called?"
        ),
        (
            "No. When `lifespan` is provided, the startup and shutdown event handlers are"
            " no longer called — it is all lifespan or all events, not both. The event "
            "handlers are the deprecated alternative."
        ),
        EN("advanced/events.md"),
        [
            (
                "fastapi/en/advanced/events.md",
                (
                    "If you provide a `lifespan` parameter, `startup` and `shutdown` event "
                    "handlers will no longer be called."
                ),
            )
        ],
    ),
    Q(
        "factual",
        ("Which FastAPI CLI option makes the server trust X-Forwarded-* headers sent by a reverse proxy?"),
        (
            "`--forwarded-allow-ips`, passing the IP addresses that should be trusted to "
            'read the forwarded headers (e.g. fastapi run --forwarded-allow-ips="*" '
            "trusts all IPs). By default the server does not interpret these headers, for"
            " security."
        ),
        EN("advanced/behind-a-proxy.md"),
        [
            (
                "fastapi/en/advanced/behind-a-proxy.md",
                (
                    "You can start FastAPI CLI with the *CLI Option* `--forwarded-allow-ips` and "
                    "pass the IP addresses that should be trusted to read those forwarded "
                    "headers."
                ),
            )
        ],
    ),
    Q(
        "factual",
        "To mount a Flask app inside FastAPI, which `WSGIMiddleware` should you use now?",
        (
            "The one from the `a2wsgi` package (pip install a2wsgi). The `WSGIMiddleware`"
            " from fastapi.middleware.wsgi is deprecated; usage is the same."
        ),
        EN("advanced/wsgi.md"),
        [
            (
                "fastapi/en/advanced/wsgi.md",
                (
                    "Previously, it was recommended to use `WSGIMiddleware` from "
                    "`fastapi.middleware.wsgi`, but it is now deprecated."
                ),
            )
        ],
    ),
    Q(
        "factual",
        (
            "If a FastAPI path operation declares a `response_model` but returns a "
            "`JSONResponse` directly, is the data filtered through the model?"
        ),
        (
            "No. A Response returned directly is sent as is: the data is not converted or"
            " filtered by the response_model and its documentation is not generated "
            "automatically. You must make sure the content is valid yourself."
        ),
        EN("advanced/custom-response.md"),
        [
            (
                "fastapi/en/advanced/custom-response.md",
                "the data won't be automatically converted (even if you declare a `response_model`)",
            )
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 的配置文档里，为什么要给 get_settings 加上 @lru_cache？",
        (
            "因为从磁盘读取 .env 等配置是比较慢的操作，加了 @lru_cache 后 Settings "
            "对象只在第一次调用时创建一次，之后每次请求都复用同一个对象，而不是每个请求都重新读取。"
        ),
        EZ("advanced/settings.md"),
        [
            (
                "fastapi/en/advanced/settings.md",
                (
                    "Reading a file from disk is normally a costly (slow) operation, so you "
                    "probably want to do it only once"
                ),
            ),
            (
                "fastapi/en/advanced/settings.md",
                "the `Settings` object will be created only once, the first time it's called.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 测试时怎么把某个依赖替换成假的实现？测试完怎么恢复？",
        (
            "使用 app.dependency_overrides 这个字典：键是原"
            "来的依赖函数，值是替代的依赖函数（例如返回一个模拟用户）。测试结束后把 "
            "app.dependency_overrides 设为空字典 {} 即可恢复。"
        ),
        EZ("advanced/testing-dependencies.md"),
        [
            (
                "fastapi/en/advanced/testing-dependencies.md",
                (
                    "your **FastAPI** application has an attribute `app.dependency_overrides`, it"
                    " is a simple `dict`."
                ),
            ),
            (
                "fastapi/en/advanced/testing-dependencies.md",
                (
                    "Then you can reset your overrides (remove them) by setting "
                    "`app.dependency_overrides` to be an empty `dict`:"
                ),
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 的一个接口更新成功时返回 200，新建条目时要返回 201，应该怎么实现？",
        (
            "直接返回一个 JSONResponse（Response 子类）并在其中"
            "设置需要的 status_code。注意直接返回的 Response "
            "不会经过模型序列化，要自己保证内容是合法 JSON。"
        ),
        EZ("advanced/additional-status-codes.md"),
        [
            (
                "fastapi/en/advanced/additional-status-codes.md",
                (
                    "you can do that by returning a `Response` directly, like a `JSONResponse`, "
                    "and set the additional status code directly."
                ),
            ),
            ("fastapi/en/advanced/additional-status-codes.md", "It won't be serialized with a model, etc."),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 的 lifespan 适合用来做什么？",
        "用来定义在应用开始接收请求之前执行一次、以及在应用关闭时执行一次的逻辑，"
        "适合整个应用共享、需要清理的资源，比如数据库连接池或加载共享的机器学习模"
        "型。",
        EZ("advanced/events.md"),
        [
            (
                "fastapi/en/advanced/events.md",
                "For example, a database connection pool, or loading a shared machine learning model.",
            )
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 中通过 Jinja2Templates 返回 TemplateResponse 时，模板名参数的位置在哪个版本发生了变化？",
        (
            "在 FastAPI 0.108.0 / Starlette 0.29.0"
            " 之前，模板名 name 是第一个参数（更早的版本里 request 还"
            "要放进 "
            "context 字典）；之后改为传入模板名、request 对象和 context 字典的新写法。"
        ),
        EZ("advanced/templates.md"),
        [
            (
                "fastapi/en/advanced/templates.md",
                "Before FastAPI 0.108.0, Starlette 0.29.0, the `name` was the first parameter.",
            )
        ],
    ),
    Q(
        "followup",
        'What if I just set it to "*"?',
        (
            "Then it trusts all incoming IPs. That is acceptable when the server sits "
            "behind a trusted proxy and only the proxy can talk to it, because then the "
            "only IP it sees is the proxy's."
        ),
        EN("advanced/behind-a-proxy.md"),
        [
            (
                "fastapi/en/advanced/behind-a-proxy.md",
                'If you set it to `--forwarded-allow-ips="*"` it would trust all the incoming IPs.',
            ),
            (
                "fastapi/en/advanced/behind-a-proxy.md",
                (
                    "If your **server** is behind a trusted **proxy** and only the proxy talks to"
                    " it, this would make it accept whatever is the IP of that **proxy**."
                ),
            ),
        ],
        history=[
            ("user", "How do I make FastAPI trust the X-Forwarded headers from my Nginx proxy?"),
            (
                "assistant",
                (
                    "Start it with fastapi run --forwarded-allow-ips and pass the IP address of "
                    "the proxy that should be trusted."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "教程里那个 HTML 页面可以直接用在生产环境吗？",
        (
            "不建议。教程把 HTML 和 JavaScript 写在一个长字符串里只"
            "是为了最简单地演示服务端；生产环境通常由 "
            "React、Vue.js、Angular 等前端框架的工具或原生移动应用来连接 WebSocket 后端。"
        ),
        EZ("advanced/websockets.md"),
        [
            (
                "fastapi/en/advanced/websockets.md",
                "This, of course, is not optimal and you wouldn't use it for production.",
            ),
            (
                "fastapi/en/advanced/websockets.md",
                (
                    "In your production system, you probably have a frontend created with a "
                    "modern framework like React, Vue.js or Angular."
                ),
            ),
        ],
        history=[
            ("user", "FastAPI 怎么用 WebSocket？"),
            (
                "assistant",
                (
                    '先安装 websockets 库，然后用 @app.websocket("/ws") 装饰一个 async 函数，接收 websocket '
                    "参数，await websocket.accept() 之后就可以收发消"
                    "息。教程里用一个内嵌的 HTML 页面做客户端。"
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "Will my response_model still filter what I return?",
        (
            "Yes. FastAPI takes the cookies (and headers and status code) from that "
            "temporal Response object and puts them into the final response, which "
            "contains the value you returned filtered by the response_model. You can also"
            " declare the Response parameter in dependencies."
        ),
        EN("advanced/response-cookies.md"),
        [
            (
                "fastapi/en/advanced/response-cookies.md",
                (
                    "And if you declared a `response_model`, it will still be used to filter and "
                    "convert the object you returned."
                ),
            )
        ],
        history=[
            ("user", "How do I set a cookie in a FastAPI response while still returning a normal dict?"),
            (
                "assistant",
                (
                    "Declare a parameter of type Response in the path operation function, call "
                    "response.set_cookie(...) on it, and return your dict as usual."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "那它的接口文档会出现在主应用的 /docs 里吗？",
        "不会。挂载的子应用是独立的 FastAPI 应用，有自己独立的 OpenAPI 和文档界面，文档在 /subapi/docs。",
        EZ("advanced/sub-applications.md"),
        [
            (
                "fastapi/en/advanced/sub-applications.md",
                "with their own independent OpenAPI and their own docs UIs",
            ),
            (
                "fastapi/en/advanced/sub-applications.md",
                ("And then, open the docs for the sub-application, at [http://127.0.0.1:8000/subapi/docs]"),
            ),
        ],
        history=[
            ("user", "FastAPI 怎么挂载一个子应用？"),
            (
                "assistant",
                '创建另一个 FastAPI 实例 subapi，然后在主应用里调用 app.mount("/subapi", subapi)。',
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Following FastAPI's settings guide, how would you run tests with different "
            "settings values than production?"
        ),
        (
            "Settings are provided by a get_settings() dependency (cached with "
            "@lru_cache). In tests you register an override in "
            "app.dependency_overrides[get_settings] that returns a new Settings object "
            "with the test values (e.g. a different admin_email); reset with "
            "app.dependency_overrides = {}."
        ),
        EN("advanced/settings.md") + EN("advanced/testing-dependencies.md"),
        [
            (
                "fastapi/en/advanced/settings.md",
                (
                    "Then it would be very easy to provide a different settings object during "
                    "testing by creating a dependency override for `get_settings`:"
                ),
            ),
            (
                "fastapi/en/advanced/testing-dependencies.md",
                (
                    "your **FastAPI** application has an attribute `app.dependency_overrides`, it"
                    " is a simple `dict`."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "How can a FastAPI server also serve an existing Flask app, and what concept "
            "from FastAPI's docs does this build on?"
        ),
        (
            "Wrap the Flask (WSGI) app with WSGIMiddleware from a2wsgi and mount it under"
            " a path, e.g. /v1. This builds on mounting sub-applications: a mounted app "
            "independently handles everything under its path, so requests under /v1/ go "
            "to Flask and the rest to FastAPI."
        ),
        EN("advanced/wsgi.md") + EN("advanced/sub-applications.md"),
        [
            ("fastapi/en/advanced/wsgi.md", "Then wrap the WSGI (e.g. Flask) app with the middleware."),
            (
                "fastapi/en/advanced/wsgi.md",
                "Now, every request under the path `/v1/` will be handled by the Flask application.",
            ),
            (
                "fastapi/en/advanced/sub-applications.md",
                ('"Mounting" means adding a completely "independent" application in a specific path'),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "What is the recommended way to add a third-party ASGI middleware to a "
            "FastAPI app, and which built-in middleware from the tutorial is added the "
            "same way?"
        ),
        (
            "Use app.add_middleware(MiddlewareClass, **options) instead of wrapping the "
            "app yourself; this keeps internal error handling and custom exception "
            "handlers working. CORSMiddleware, used for cross-origin requests, is added "
            "the same way."
        ),
        EN("advanced/middleware.md") + EN("tutorial/cors.md"),
        [
            (
                "fastapi/en/advanced/middleware.md",
                "For that, you use `app.add_middleware()` (as in the example for CORS).",
            ),
            (
                "fastapi/en/advanced/middleware.md",
                (
                    "makes sure that the internal middlewares handle server errors and custom "
                    "exception handlers work properly."
                ),
            ),
        ],
    ),
]
