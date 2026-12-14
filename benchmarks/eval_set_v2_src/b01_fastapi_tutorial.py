# Batch 01 — FastAPI tutorial pages not covered by v1.
from _q import EN, EZ, Q

ITEMS = [
    Q(
        "factual",
        (
            "Where is `Field` imported from when you add validation to Pydantic model "
            "attributes in a FastAPI app?"
        ),
        (
            "From `pydantic`, not from `fastapi` — unlike `Query`, `Path` and `Body`, "
            "which are imported from `fastapi`."
        ),
        EN("tutorial/body-fields.md"),
        [
            (
                "fastapi/en/tutorial/body-fields.md",
                "Notice that `Field` is imported directly from `pydantic`, not from `fastapi`",
            )
        ],
    ),
    Q(
        "factual",
        ("Which Pydantic option does the FastAPI tutorial use to implement partial updates with PATCH?"),
        (
            "`exclude_unset=True` in the model's `.model_dump()`, e.g. "
            "`item.model_dump(exclude_unset=True)`, which produces a dict with only the "
            "fields that were actually set, so defaults do not overwrite stored values."
        ),
        EN("tutorial/body-updates.md"),
        [("fastapi/en/tutorial/body-updates.md", "Like `item.model_dump(exclude_unset=True)`.")],
    ),
    Q(
        "factual",
        "Does FastAPI's `jsonable_encoder` return a JSON string?",
        (
            "No. It returns a standard Python data structure (e.g. a dict) whose values "
            "are all JSON-compatible — for example a Pydantic model becomes a dict and a "
            "datetime becomes an ISO-format str. The result can then be passed to "
            "json.dumps()."
        ),
        EN("tutorial/encoder.md"),
        [
            (
                "fastapi/en/tutorial/encoder.md",
                "It doesn't return a large `str` containing the data in JSON format (as a string).",
            )
        ],
    ),
    Q(
        "factual",
        "How is a `datetime.timedelta` value represented in FastAPI requests and responses?",
        ("As a float of total seconds (Pydantic can also represent it with ISO 8601 time-diff encoding)."),
        EN("tutorial/extra-data-types.md"),
        [
            (
                "fastapi/en/tutorial/extra-data-types.md",
                "In requests and responses will be represented as a `float` of total seconds.",
            )
        ],
    ),
    Q(
        "factual",
        ("Which FastAPI application metadata field requires OpenAPI 3.1.0 and FastAPI 0.99.0 or later?"),
        "`summary` — a short summary of the API.",
        EN("tutorial/metadata.md"),
        [
            (
                "fastapi/en/tutorial/metadata.md",
                ("A short summary of the API. <small>Available since OpenAPI 3.1.0, FastAPI 0.99.0.</small>"),
            )
        ],
    ),
    Q(
        "factual",
        ("If a FastAPI model declares `tags: set[str]` and a request contains duplicate tags, what happens?"),
        (
            "The duplicates are removed: the data is converted to a set of unique items, "
            "it is output as unique items, and it is documented accordingly."
        ),
        EN("tutorial/body-nested-models.md"),
        [
            (
                "fastapi/en/tutorial/body-nested-models.md",
                (
                    "With this, even if you receive a request with duplicate data, it will be "
                    "converted to a set of unique items."
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "为什么在 FastAPI 的 /docs 页面里点 Execute 测试 Cookie 参数，总是像没填值一样报错？",
        (
            "因为文档界面是用 JavaScript 发请求的，而浏览器不允许 Jav"
            "aScript 随意操作 Cookie，所以填了值 Cookie "
            "也不会被发送，看到的就是没填值时的错误。"
        ),
        EZ("tutorial/cookie-params.md"),
        [
            (
                "fastapi/en/tutorial/cookie-params.md",
                "because the docs UI works with **JavaScript**, the cookies won't be sent",
            )
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 的 Header 参数会把参数名里的下划线怎么处理？怎么关闭这个行为？",
        (
            "默认会把下划线 _ 转成连字符 -（例如 user_agent 对应 U"
            "ser-Agent 请求头，且请求头不区分大小写）；把 Header 的"
            " "
            "convert_underscores 参数设为 False 可以关闭。"
        ),
        EZ("tutorial/header-params.md"),
        [
            (
                "fastapi/en/tutorial/header-params.md",
                (
                    "So, by default, `Header` will convert the parameter names characters from "
                    "underscore (`_`) to hyphen (`-`) to extract and document the headers."
                ),
            ),
            (
                "fastapi/en/tutorial/header-params.md",
                "set the parameter `convert_underscores` of `Header` to `False`",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 里，后台任务是在中间件之前还是之后运行？",
        "之后。后台任务会在所有中间件执行完之后才运行；带 yield 的依赖的退出代码也在中间件之后运行。",
        EZ("tutorial/middleware.md"),
        [("fastapi/en/tutorial/middleware.md", "they will run *after* all the middleware.")],
    ),
    Q(
        "crosslingual",
        "FastAPI 一个路径操作同时声明了 item 和 user 两个 Pydantic 模型参数时，请求体 JSON 应该长什么样？",
        'FastAPI 会用参数名作为请求体里的键，期望的 JSON 形如 {"'
        'item": {...}, "user": {...}}，每个键下面是对'
        "应模型的数据。",
        EZ("tutorial/body-multiple-params.md"),
        [
            (
                "fastapi/en/tutorial/body-multiple-params.md",
                "So, it will then use the parameter names as keys (field names) in the body",
            )
        ],
    ),
    Q(
        "crosslingual",
        'FastAPI 调试教程里为什么要把 uvicorn.run 写在 if __name__ == "__main__" 下面？',
        (
            "这样直接运行文件（python myapp.py）时会启动服务器，而被别的文件 import "
            "时不会执行；因为服务器是在代码里直接启动的，就可以直接用编辑器的调试器运行这个程序。"
        ),
        EZ("tutorial/debugging.md"),
        [
            ("fastapi/en/tutorial/debugging.md", "but is not called when another file imports it, like in:"),
            (
                "fastapi/en/tutorial/debugging.md",
                (
                    "Because you are running the Uvicorn server directly from your code, you can "
                    "call your Python program (your FastAPI application) directly from the "
                    "debugger."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "And what goes wrong if I use PUT for that instead?",
        (
            "PUT replaces the stored data. If the body omits an attribute that is already"
            " stored (e.g. tax 20.2), the input model fills in its default value (tax "
            "10.5) and that default is saved, silently overwriting the stored value."
        ),
        EZ("tutorial/body-updates.md"),
        [
            (
                "fastapi/en/tutorial/body-updates.md",
                'the input model would take the default value of `"tax": 10.5`.',
            )
        ],
        history=[
            ("user", "How do I partially update an item in FastAPI?"),
            (
                "assistant",
                (
                    "Use PATCH, and dump the input with item.model_dump(exclude_unset=True) so "
                    "that only the fields the client actually sent are applied to the stored "
                    "item."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "为什么一定要用它？直接写成普通参数不行吗？",
        "不行。不用 Header 声明的话，这个参数会被当成查询参数来解析。",
        EZ("tutorial/header-params.md"),
        [
            (
                "fastapi/en/tutorial/header-params.md",
                (
                    "To declare headers, you need to use `Header`, because otherwise the "
                    "parameters would be interpreted as query parameters."
                ),
            )
        ],
        history=[
            ("user", "FastAPI 怎么声明请求头参数？"),
            (
                "assistant",
                (
                    "从 fastapi 导入 Header，然后像 Query 一样声明参数，例如 user_agent: str | None = "
                    "Header(default=None)。"
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "What does it do with a datetime field?",
        (
            "It converts the datetime to a str in ISO 8601 format (and the Pydantic model"
            " itself to a dict), because a JSON-only store cannot hold datetime objects."
        ),
        EN("tutorial/encoder.md"),
        [
            (
                "fastapi/en/tutorial/encoder.md",
                (
                    "In this example, it would convert the Pydantic model to a `dict`, and the "
                    "`datetime` to a `str`."
                ),
            )
        ],
        history=[
            ("user", "What is jsonable_encoder for in FastAPI?"),
            (
                "assistant",
                (
                    "It converts objects such as Pydantic models into JSON-compatible data, for "
                    "example before storing them in a database that only accepts JSON."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "我在里面加了自定义响应头，但浏览器里的前端读不到，怎么办？",
        (
            "需要把这些自定义响应头加到 CORS 配置里，用 CORSMiddleware 的 expose_headers "
            "参数暴露出来，浏览器端才能看到。自定义私有头可以用 X- 前缀。"
        ),
        EZ("tutorial/middleware.md") + EZ("tutorial/cors.md"),
        [
            (
                "fastapi/en/tutorial/middleware.md",
                (
                    "But if you have custom headers that you want a client in a browser to be "
                    "able to see, you need to add them to your CORS configurations"
                ),
            )
        ],
        history=[
            ("user", "FastAPI 怎么写一个中间件？"),
            (
                "assistant",
                (
                    '在函数上加 @app.middleware("http") 装饰器，函数'
                    "接收 request 和 call_next 两个参数，调用 "
                    "call_next(request) 拿到响应后可以再修改它。"
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "In FastAPI, what happens if you declare a cookie or a header parameter "
            "without using `Cookie` or `Header`, and what extra conversion does only "
            "`Header` perform?"
        ),
        (
            "Without `Cookie`/`Header` the parameter is interpreted as a query parameter."
            " Only `Header` adds automatic conversion of underscores to hyphens in the "
            "parameter name (disable with convert_underscores=False); `Cookie` has no "
            "such conversion."
        ),
        EN("tutorial/cookie-params.md") + EN("tutorial/header-params.md"),
        [
            (
                "fastapi/en/tutorial/cookie-params.md",
                (
                    "To declare cookies, you need to use `Cookie`, because otherwise the "
                    "parameters would be interpreted as query parameters."
                ),
            ),
            (
                "fastapi/en/tutorial/header-params.md",
                (
                    "`Header` has a little extra functionality on top of what `Path`, `Query` and"
                    " `Cookie` provide."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "In FastAPI's PUT update example, why is the incoming item passed through "
            "`jsonable_encoder` before it is stored, and what is the risk of sending a "
            "PUT body that omits a field?"
        ),
        (
            "jsonable_encoder turns the Pydantic model into JSON-compatible data (a dict,"
            " with datetime converted to an ISO str) so it can be stored in a JSON-only "
            "store. PUT replaces the stored data, so an omitted field takes the input "
            "model's default value and overwrites what was stored."
        ),
        EN("tutorial/body-updates.md") + EN("tutorial/encoder.md"),
        [
            (
                "fastapi/en/tutorial/body-updates.md",
                (
                    "You can use the `jsonable_encoder` to convert the input data to data that "
                    "can be stored as JSON"
                ),
            ),
            (
                "fastapi/en/tutorial/encoder.md",
                "It receives an object, like a Pydantic model, and returns a JSON compatible version:",
            ),
            (
                "fastapi/en/tutorial/body-updates.md",
                "`PUT` is used to receive data that should replace the existing data.",
            ),
        ],
    ),
]
