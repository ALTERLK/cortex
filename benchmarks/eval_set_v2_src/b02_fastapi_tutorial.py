# Batch 02 — more FastAPI tutorial pages.
from _q import EN, EZ, Q

ITEMS = [
    Q(
        "factual",
        ("If you give a FastAPI path parameter a default value of None, does it become optional?"),
        (
            "No. A path parameter is always required because it is part of the path; "
            "declaring None or another default does not change that."
        ),
        EN("tutorial/path-params-numeric-validations.md"),
        [
            (
                "fastapi/en/tutorial/path-params-numeric-validations.md",
                "A path parameter is always required as it has to be part of the path.",
            )
        ],
    ),
    Q(
        "factual",
        (
            "What does FastAPI do when a path operation returns data that does not match "
            "its declared return type, for example with a required field missing?"
        ),
        (
            "It treats it as a bug in the app code and returns a server error instead of "
            "sending incorrect data, so clients can rely on the declared shape."
        ),
        EN("tutorial/response-model.md"),
        [
            (
                "fastapi/en/tutorial/response-model.md",
                "it will return a server error instead of returning incorrect data.",
            )
        ],
    ),
    Q(
        "factual",
        (
            "For request examples in FastAPI 0.99.0 and later, should you use the "
            "`example` keyword or `examples`?"
        ),
        (
            "`examples`. OpenAPI 3.1.0 (used since FastAPI 0.99.0) supports `examples`, "
            "which is part of the JSON Schema standard; the single `example` keyword is "
            "still supported but deprecated, so you are encouraged to migrate to "
            "`examples`."
        ),
        EN("tutorial/schema-extra-example.md"),
        [
            (
                "fastapi/en/tutorial/schema-extra-example.md",
                "So you are encouraged to migrate `example` to `examples`.",
            )
        ],
    ),
    Q(
        "factual",
        ("How is mounting a `StaticFiles` app in FastAPI different from including an `APIRouter`?"),
        (
            "A mounted application is completely independent: it handles all sub-paths "
            "under its mount path, and the main app's OpenAPI schema and docs do not "
            "include anything from it. An APIRouter's routes are part of the main app."
        ),
        EN("tutorial/static-files.md"),
        [
            (
                "fastapi/en/tutorial/static-files.md",
                (
                    "This is different from using an `APIRouter` as a mounted application is "
                    "completely independent."
                ),
            )
        ],
    ),
    Q(
        "factual",
        "Which package must be installed before a FastAPI app can receive HTML form data?",
        "`python-multipart` (e.g. pip install python-multipart).",
        EN("tutorial/request-forms.md"),
        [("fastapi/en/tutorial/request-forms.md", "To use forms, first install [`python-multipart`]")],
    ),
    Q(
        "factual",
        (
            "In which FastAPI version was Server-Sent Events support added, and which "
            "response class do you set to use it?"
        ),
        (
            "FastAPI 0.135.0. You yield items from the path operation function and set "
            "response_class=EventSourceResponse, imported from fastapi.sse."
        ),
        EN("tutorial/server-sent-events.md"),
        [
            ("fastapi/en/tutorial/server-sent-events.md", "Added in FastAPI 0.135.0."),
            ("fastapi/en/tutorial/server-sent-events.md", "set `response_class=EventSourceResponse`."),
        ],
    ),
    Q(
        "factual",
        ("Why does FastAPI's SQL tutorial create the SQLite engine with `check_same_thread=False`?"),
        (
            "Because one request can use more than one thread (for example in "
            "dependencies), so FastAPI must be able to use the same SQLite database from "
            "different threads. The code still uses a single session per request."
        ),
        EN("tutorial/sql-databases.md"),
        [
            (
                "fastapi/en/tutorial/sql-databases.md",
                (
                    "Using `check_same_thread=False` allows FastAPI to use the same SQLite "
                    "database in different threads."
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 里设置响应状态码的 status_code，是写在路径操作函数的参数里，还是写在装饰器里？",
        (
            "写在装饰器方法（@app.get、@app.post 等）的参数里，不是"
            "路径操作函数的参数。它接收数字状态码，也可以接收 IntEnum，例如 "
            "Python 的 http.HTTPStatus。"
        ),
        EZ("tutorial/response-status-code.md"),
        [
            (
                "fastapi/en/tutorial/response-status-code.md",
                (
                    'Notice that `status_code` is a parameter of the "decorator" method (`get`, '
                    "`post`, etc). Not of your *path operation function*, like all the parameters"
                    " and body."
                ),
            ),
            (
                "fastapi/en/tutorial/response-status-code.md",
                "`status_code` can alternatively also receive an `IntEnum`",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "用 FastAPI 的 TestClient 写测试时，测试函数要写成 async def 吗？",
        "不需要。测试函数是普通的 def，调用 client 也是普通调用、不用"
        " await，这样可以直接用 pytest。使用前需要先安装 httpx"
        "。",
        EZ("tutorial/testing.md"),
        [
            (
                "fastapi/en/tutorial/testing.md",
                "Notice that the testing functions are normal `def`, not `async def`.",
            ),
            ("fastapi/en/tutorial/testing.md", "To use `TestClient`, first install [`httpx`]"),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 里相当于 Flask Blueprints 的组件是什么？",
        "APIRouter。大型应用可以在各个模块里用 APIRouter 定义路径操作，再在主应用里引入。",
        EZ("tutorial/bigger-applications.md"),
        [
            (
                "fastapi/en/tutorial/bigger-applications.md",
                "If you come from Flask, this would be the equivalent of Flask's Blueprints.",
            ),
            (
                "fastapi/en/tutorial/bigger-applications.md",
                "You can create the *path operations* for that module using `APIRouter`.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 官方的 SQL 数据库教程用的是哪个库？它基于什么构建？",
        (
            "用的是 SQLModel，它基于 SQLAlchemy 和 Pydant"
            "ic 构建，由 FastAPI 的同一位作者开发。教程示例使用 "
            "SQLite，但也可以用 SQLAlchemy 支持的其他数据库，如 PostgreSQL、MySQL。"
        ),
        EZ("tutorial/sql-databases.md"),
        [
            (
                "fastapi/en/tutorial/sql-databases.md",
                ("**SQLModel** is built on top of [SQLAlchemy](https://www.sqlalchemy.org/) and Pydantic."),
            )
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 的 JSON Lines 流式响应用的是什么 Content-Type？这个功能是哪个版本加的？",
        (
            "Content-Type 是 application/jsonl（而不是 application/json），每行一个 JSON 对象；在 "
            "FastAPI 0.134.0 中加入。"
        ),
        EZ("tutorial/stream-json-lines.md"),
        [
            (
                "fastapi/en/tutorial/stream-json-lines.md",
                (
                    "A response would have a content type of `application/jsonl` (instead of "
                    "`application/json`)"
                ),
            ),
            ("fastapi/en/tutorial/stream-json-lines.md", "Added in FastAPI 0.134.0."),
        ],
    ),
    Q(
        "followup",
        "Why can't I just declare them as plain str parameters?",
        (
            "Without `Form`, FastAPI would interpret those parameters as query parameters"
            " or JSON body parameters, not as form fields."
        ),
        EN("tutorial/request-forms.md"),
        [
            (
                "fastapi/en/tutorial/request-forms.md",
                (
                    "To declare form bodies, you need to use `Form` explicitly, because without "
                    "it the parameters would be interpreted as query parameters or body (JSON) "
                    "parameters."
                ),
            )
        ],
        history=[
            ("user", "How do I accept form fields such as username and password in FastAPI?"),
            (
                "assistant",
                (
                    "Install python-multipart, import Form from fastapi, and declare the "
                    "parameters with it, e.g. username: Annotated[str, Form()]."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "那每次 yield 出来的对象是怎么发给客户端的？",
        "每个 yield 出来的项都会被编码成 JSON，放在一个 SSE 事件的 data: 字段里发送给客户端。",
        EZ("tutorial/server-sent-events.md"),
        [
            (
                "fastapi/en/tutorial/server-sent-events.md",
                "Each yielded item is encoded as JSON and sent in the `data:` field of an SSE event.",
            )
        ],
        history=[
            ("user", "FastAPI 怎么做 SSE 流式输出？"),
            (
                "assistant",
                (
                    "从 fastapi.sse 导入 EventSourceResponse，在路径操作函数里用 yield 逐个产出数据，并设置 "
                    "response_class=EventSourceResponse。"
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "Why does that matter for security?",
        (
            "Because FastAPI limits and filters the output data to what the return type "
            "defines, so extra data (for example a password field on the returned object)"
            " is not sent to the client."
        ),
        EN("tutorial/response-model.md"),
        [
            (
                "fastapi/en/tutorial/response-model.md",
                "It will **limit and filter** the output data to what is defined in the return type.",
            )
        ],
        history=[
            ("user", "What does a return type annotation do on a FastAPI path operation?"),
            (
                "assistant",
                (
                    "FastAPI uses it to validate the returned data, add a JSON Schema for the "
                    "response to OpenAPI, and serialize the data with Pydantic."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "这里面三个 static 分别是什么意思？",
        (
            '第一个 "/static" 是这个子应用挂载的子路径，所有以 /stat'
            'ic 开头的路径都由它处理；directory="static" '
            '是存放静态文件的目录名；name="static" 是给它起的名字，供 '
            "FastAPI 内部使用。三者都可以按需改成别的值。"
        ),
        EZ("tutorial/static-files.md"),
        [
            (
                "fastapi/en/tutorial/static-files.md",
                ('The first `"/static"` refers to the sub-path this "sub-application" will be "mounted" on.'),
            ),
            (
                "fastapi/en/tutorial/static-files.md",
                (
                    'The `directory="static"` refers to the name of the directory that contains '
                    "your static files."
                ),
            ),
            (
                "fastapi/en/tutorial/static-files.md",
                'The `name="static"` gives it a name that can be used internally by **FastAPI**.',
            ),
        ],
        history=[
            ("user", "FastAPI 怎么提供静态文件？"),
            (
                "assistant",
                (
                    '导入 StaticFiles，然后 app.mount("/static", StaticFiles(directory="static"), '
                    'name="static")。'
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "In FastAPI, how do you make sure a user's password never appears in an API "
            "response, even though the input model contains it?"
        ),
        (
            "Use separate models: an input model with the password and an output model "
            "without it, and declare the output model as the response model / return "
            "type. FastAPI filters the returned data to the declared output model, so the"
            " password is dropped even if the returned object contains it. (The database "
            "model would store a hashed password, never plaintext.)"
        ),
        EN("tutorial/extra-models.md") + EN("tutorial/response-model.md"),
        [
            ("fastapi/en/tutorial/extra-models.md", "The **output model** should not have a password."),
            (
                "fastapi/en/tutorial/response-model.md",
                "It will **limit and filter** the output data to what is defined in the return type.",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "FastAPI offers both JSON Lines streaming and Server-Sent Events. How do the "
            "two differ in format and browser support?"
        ),
        (
            "JSON Lines sends one JSON object per line with content type "
            "application/jsonl. SSE uses the text/event-stream format, where each event "
            "is a text block with fields like data, event, id and retry; browsers support"
            " it natively through the EventSource API. In FastAPI's SSE each yielded item"
            " is JSON-encoded into the data: field."
        ),
        EN("tutorial/stream-json-lines.md") + EN("tutorial/server-sent-events.md"),
        [
            (
                "fastapi/en/tutorial/stream-json-lines.md",
                "which is a format where you send one JSON object per line.",
            ),
            (
                "fastapi/en/tutorial/server-sent-events.md",
                "but uses the `text/event-stream` format, which is supported natively by browsers",
            ),
        ],
    ),
]
