# Batch 04 — FastAPI deployment, dependencies, security.
from _q import EN, EZ, Q

ITEMS = [
    Q(
        "factual",
        (
            "If two dependencies of the same FastAPI path operation share a common sub-"
            "dependency, how many times is that sub-dependency called per request?"
        ),
        (
            "Once. FastAPI caches the returned value for that request and passes it to "
            "every dependant. To force a fresh call each time, use Depends(..., "
            "use_cache=False)."
        ),
        EN("tutorial/dependencies/sub-dependencies.md"),
        [
            (
                "fastapi/en/tutorial/dependencies/sub-dependencies.md",
                "**FastAPI** will know to call that sub-dependency only once per request.",
            ),
            (
                "fastapi/en/tutorial/dependencies/sub-dependencies.md",
                "you can set the parameter `use_cache=False` when using `Depends`:",
            ),
        ],
    ),
    Q(
        "factual",
        "Should you pin the Starlette version in a FastAPI project?",
        (
            "No. Each FastAPI version uses a specific newer Starlette version, so let "
            "FastAPI choose it. (Pydantic, by contrast, can be pinned to any version "
            "above 1.0.0 that works for you.)"
        ),
        EN("deployment/versions.md"),
        [("fastapi/en/deployment/versions.md", "You shouldn't pin the version of `starlette`.")],
    ),
    Q(
        "factual",
        (
            "According to FastAPI's HTTPS guide, what lets a single server with one IP "
            "address serve several HTTPS domains, each with its own certificate?"
        ),
        "SNI (Server Name Indication), an extension to the TLS protocol.",
        EN("deployment/https.md"),
        [
            (
                "fastapi/en/deployment/https.md",
                (
                    "This SNI extension allows one single server (with a **single IP address**) "
                    "to have **several HTTPS certificates**"
                ),
            )
        ],
    ),
    Q(
        "factual",
        ("Which package and hashing algorithm does FastAPI's JWT tutorial recommend for hashing passwords?"),
        (
            "pwdlib with the Argon2 algorithm, installed with pip install "
            '"pwdlib[argon2]". (PyJWT is used separately to sign and verify the tokens.)'
        ),
        EN("tutorial/security/oauth2-jwt.md"),
        [
            (
                "fastapi/en/tutorial/security/oauth2-jwt.md",
                "pwdlib is a great Python package to handle password hashes.",
            ),
            ("fastapi/en/tutorial/security/oauth2-jwt.md", 'The recommended algorithm is "Argon2".'),
        ],
    ),
    Q(
        "crosslingual",
        "用 fastapi 命令怎么启动多个 worker 进程？在 Kubernetes 上也推荐这么做吗？",
        (
            "用 --workers 选项，例如 fastapi run --work"
            "ers 4 main.py（uvicorn 命令同样有 --worker"
            "s）。在"
            " Kubernetes 上通常不用多 worker，而是每个容器只运行一个 Uvicorn 进程，由集群负责复制。"
        ),
        EZ("deployment/server-workers.md"),
        [
            (
                "fastapi/en/deployment/server-workers.md",
                "You can start multiple workers with the `--workers` command line option:",
            ),
            (
                "fastapi/en/deployment/server-workers.md",
                (
                    "In particular, when running on **Kubernetes** you will probably **not** want"
                    " to use workers and instead run **a single Uvicorn process per container**"
                ),
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI 带 yield 的依赖里，如果用 except 捕获了异常却没有重新抛出，会发生什么？",
        (
            "客户端仍会收到 HTTP 500 内部服务器错误，但服务器端不会有任何日"
            "志或错误提示，FastAPI 察觉不到发生过异常。所以除非抛出别的 "
            "HTTPException，否则应该用 raise 重新抛出原异常。"
        ),
        EZ("tutorial/dependencies/dependencies-with-yield.md"),
        [
            (
                "fastapi/en/tutorial/dependencies/dependencies-with-yield.md",
                ("but the server will **not have any logs** or any other indication of what was the error."),
            ),
            (
                "fastapi/en/tutorial/dependencies/dependencies-with-yield.md",
                "**you should re-raise the original exception**.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "FastAPI JWT 教程里，token 的 sub 字段应该放什么？",
        "放在整个应用里唯一的标识符，并且是字符串。为避免不同类型实体的 ID 冲"
        "突，可以加前缀，例如 username:johndoe。",
        EZ("tutorial/security/oauth2-jwt.md"),
        [
            (
                "fastapi/en/tutorial/security/oauth2-jwt.md",
                (
                    "the `sub` key should have a unique identifier across the entire application,"
                    " and it should be a string."
                ),
            ),
            (
                "fastapi/en/tutorial/security/oauth2-jwt.md",
                "So, in this example, the value of `sub` could have been: `username:johndoe`.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "fastapi run 默认使用哪个 ASGI 服务器？文档还列了哪些替代品？",
        (
            "默认使用 Uvicorn。替代的 ASGI 服务器有 Hypercorn"
            "（支持 HTTP/2 和 Trio）、Daphne（为 Django "
            "Channels 构建）、Granian（用 Rust 写的 HTTP 服务器）等。"
        ),
        EZ("deployment/manually.md"),
        [
            (
                "fastapi/en/deployment/manually.md",
                (
                    "an ASGI server program like **Uvicorn**, this is the one that comes by "
                    "default in the `fastapi` command."
                ),
            ),
            (
                "fastapi/en/deployment/manually.md",
                ("[Daphne](https://github.com/django/daphne): the ASGI server built for Django Channels."),
            ),
        ],
    ),
    Q(
        "followup",
        "Can I apply that to every endpoint in the app at once?",
        (
            "Yes. Pass the dependencies list to the FastAPI application itself, e.g. "
            "FastAPI(dependencies=[Depends(verify_token)]); they are then applied to all "
            "path operations. For a group of path operations you can declare dependencies"
            " on an APIRouter."
        ),
        EN("tutorial/dependencies/global-dependencies.md"),
        [
            (
                "fastapi/en/tutorial/dependencies/global-dependencies.md",
                "you can add them to the `FastAPI` application.",
            ),
            (
                "fastapi/en/tutorial/dependencies/global-dependencies.md",
                "In that case, they will be applied to all the *path operations* in the application:",
            ),
        ],
        history=[
            ("user", "How do I run a dependency for one path operation when I don't need its return value?"),
            (
                "assistant",
                (
                    "Add it to the path operation decorator instead of a parameter: "
                    '@app.get("/items/", dependencies=[Depends(verify_token)]).'
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "那能直接用一个类吗？比返回 dict 好在哪？",
        "可以。类也是可调用对象，FastAPI 会调用类来创建实例并注入。和返回"
        " dict 相比，编辑器知道实例的属性和类型，可以提供代码补全和类型检查"
        "。",
        EZ("tutorial/dependencies/classes-as-dependencies.md"),
        [
            (
                "fastapi/en/tutorial/dependencies/classes-as-dependencies.md",
                ("And we know that editors can't provide a lot of support (like completion) for `dict`s"),
            ),
            (
                "fastapi/en/tutorial/dependencies/classes-as-dependencies.md",
                'The key factor is that a dependency should be a "callable".',
            ),
        ],
        history=[
            ("user", "FastAPI 的依赖一定要写成函数吗？"),
            ("assistant", "不一定，依赖只要是可调用对象（callable）就行。"),
        ],
    ),
    Q(
        "followup",
        "Why is it still on 0.x versions — does that mean it isn't production ready?",
        (
            "No. FastAPI is used in production in many systems and keeps 100% test "
            "coverage. The 0.x versions follow Semantic Versioning to signal that, "
            "because development moves quickly, any version could include breaking "
            "changes — hence the advice to pin."
        ),
        EN("deployment/versions.md"),
        [
            (
                "fastapi/en/deployment/versions.md",
                (
                    "That's why the current versions are still `0.x.x`, this reflects that each "
                    "version could potentially have breaking changes."
                ),
            )
        ],
        history=[
            ("user", "How should I pin FastAPI in requirements.txt?"),
            (
                "assistant",
                (
                    "Pin it to the version you know works, e.g. fastapi[standard]==0.112.0, or a "
                    "range such as fastapi[standard]>=0.112.0,<0.113.0."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "yield 后面的关闭代码是什么时候执行的？能提前吗？",
        (
            '默认（scope="request"）在响应发送给客户端之后才执行。如果'
            "确定路径操作函数返回后不再需要它，可以用 "
            'Depends(scope="function")，让它在函数返回后、响应发送之前就关闭。'
        ),
        EZ("tutorial/dependencies/dependencies-with-yield.md"),
        [
            (
                "fastapi/en/tutorial/dependencies/dependencies-with-yield.md",
                (
                    "Normally the exit code of dependencies with `yield` is executed **after the "
                    "response** is sent to the client."
                ),
            ),
            (
                "fastapi/en/tutorial/dependencies/dependencies-with-yield.md",
                (
                    'you can use `Depends(scope="function")` to tell FastAPI that it should close'
                    " the dependency after the *path operation function* returns"
                ),
            ),
        ],
        history=[
            ("user", "怎么用 FastAPI 的依赖创建数据库会话，并在用完后关闭？"),
            (
                "assistant",
                "写一个带 yield 的依赖：先创建会话，用 yield 把它交出去，yield 之后的代码负责关闭会话。",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "FastAPI's docs describe two ways to use several CPU cores. What are they, "
            "and when should you not use worker processes?"
        ),
        (
            "Run multiple worker processes with --workers in the fastapi or uvicorn "
            "command; or, with a distributed container system such as Kubernetes, run a "
            "single Uvicorn process per container and let the cluster handle replication "
            "and load balancing. In the Kubernetes/cluster case you should not use "
            "workers."
        ),
        EN("deployment/server-workers.md") + EN("deployment/docker.md"),
        [
            (
                "fastapi/en/deployment/server-workers.md",
                "You can start multiple workers with the `--workers` command line option:",
            ),
            (
                "fastapi/en/deployment/docker.md",
                "running **a single Uvicorn process** instead of using multiple Uvicorn workers.",
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "In FastAPI's OAuth2 password-flow tutorials, where does the client send the "
            "username and password, and how is the returned JWT signed?"
        ),
        (
            "The client sends username and password as form data to the tokenUrl declared"
            ' on OAuth2PasswordBearer (tokenUrl="token", the /token path operation, which'
            " reads them with OAuth2PasswordRequestForm). The JWT is signed with a "
            "SECRET_KEY (e.g. generated with openssl rand -hex 32) using the HS256 "
            "algorithm."
        ),
        EN("tutorial/security/first-steps.md") + EN("tutorial/security/oauth2-jwt.md"),
        [
            (
                "fastapi/en/tutorial/security/first-steps.md",
                (
                    "sends that `username` and `password` to a specific URL in our API (declared "
                    'with `tokenUrl="token"`).'
                ),
            ),
            (
                "fastapi/en/tutorial/security/oauth2-jwt.md",
                (
                    "Create a variable `ALGORITHM` with the algorithm used to sign the JWT token "
                    'and set it to `"HS256"`.'
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Why must the FastAPI login endpoint read username and password as form "
            "fields rather than JSON, and which FastAPI class handles that?"
        ),
        (
            "The OAuth2 password flow spec requires the fields to be named exactly "
            "username and password and sent as form fields, not JSON. FastAPI's "
            "OAuth2PasswordRequestForm is a class dependency that declares that form body"
            " for the /token path operation (forms need python-multipart)."
        ),
        EN("tutorial/request-forms.md") + EN("tutorial/security/simple-oauth2.md"),
        [
            (
                "fastapi/en/tutorial/request-forms.md",
                (
                    'The <dfn title="specification">spec</dfn> requires the fields to be exactly '
                    "named `username` and `password`, and to be sent as form fields, not JSON."
                ),
            ),
            (
                "fastapi/en/tutorial/security/simple-oauth2.md",
                "`OAuth2PasswordRequestForm` is a class dependency that declares a form body with:",
            ),
        ],
    ),
]
