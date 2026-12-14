# Batch 09 — unanswerable questions. The right response is a refusal.
#
# Two subtypes:
#   out_of_domain — a topic the corpus does not cover at all;
#   near_miss     — in the corpus's domain (FastAPI, uv, the four papers,
#                   Docker, pytest, Nginx…) or a false premise about it, so
#                   retrieval returns plausible passages that do not answer.
# `absent` lists regexes that must match nowhere in the corpus; build.py
# checks them, so "unanswerable" is verified rather than assumed.
from _q import Q


def N(question, subtype, absent, note=None):
    item = Q(
        "unanswerable",
        question,
        "I don't have information about that in the provided documents.",
        [],
        [],
        note=note,
    )
    item["subtype"] = subtype
    item["absent"] = absent
    return item


OOD, NEAR = "out_of_domain", "near_miss"

ITEMS = [
    N(
        "Spring Boot 的 @Autowired 注解是怎么完成依赖注入的？",
        OOD,
        [r"Spring Boot", r"Autowired"],
        note="Dependency injection is a FastAPI topic; Spring is not in the corpus.",
    ),
    N("How do you reclaim disk space in PostgreSQL with VACUUM FULL?", OOD, [r"VACUUM"]),
    N("Terraform 的 state 文件在团队协作时应该怎么存放和加锁？", OOD, [r"Terraform"]),
    N("What is the difference between git rebase and git merge?", OOD, [r"rebase"]),
    N(
        "TCP 拥塞控制里的慢启动和拥塞避免是怎么工作的？",
        OOD,
        [r"slow start", r"congestion", r"拥塞"],
        note="TCP appears in the HTTPS guide, congestion control does not.",
    ),
    N("When should I use CSS Grid instead of Flexbox?", OOD, [r"CSS Grid", r"Flexbox"]),
    N(
        "Redis 的 RDB 快照和 AOF 持久化各有什么优缺点？",
        OOD,
        [r"append-only file", r"appendonly", r"Redis persistence"],
    ),
    N(
        "How does a Kubernetes HorizontalPodAutoscaler decide when to add pods?",
        OOD,
        [r"HorizontalPodAutoscaler"],
    ),
    N("红黑树插入一个节点的时间复杂度是多少？为什么？", OOD, [r"red-black", r"红黑树"]),
    N(
        "Go 语言的 select 语句如何同时等待多个 channel？",
        OOD,
        [r"select statement", r"select 语句"],
        note="Go is mentioned once in the async page, without select.",
    ),
    N("How do I fine-tune a LoRA adapter with Hugging Face PEFT?", OOD, [r"PEFT"]),
    N("Vue 3 的组合式 API 和选项式 API 有什么区别？", OOD, [r"Composition API", r"组合式"]),
    N(
        "What is the default transaction isolation level in MySQL InnoDB?",
        OOD,
        [r"InnoDB", r"isolation level"],
    ),
    N("C++ 的 unique_ptr 和 shared_ptr 有什么区别？", OOD, [r"unique_ptr", r"shared_ptr"]),
    N(
        "How do you add a HEALTHCHECK instruction to the Dockerfile of a FastAPI app?",
        NEAR,
        [r"HEALTHCHECK"],
        note="The Docker guides are in the corpus; HEALTHCHECK is not.",
    ),
    N("How does Nginx's least_conn load-balancing method choose an upstream server?", NEAR, [r"least_conn"]),
    N("pytest 的 --strict-markers 参数有什么作用？", NEAR, [r"strict-markers"]),
    N(
        ("What BLEU score did the Transformer achieve on WMT 2014 English-to-Chinese translation?"),
        NEAR,
        [r"English-to-Chinese", r"English-Chinese"],
        note="False premise: only En-De and En-Fr were reported.",
    ),
    N(
        "ReAct 在 GSM8K 数学题上的准确率是多少？",
        NEAR,
        [r"ReAct.{0,100}GSM8K", r"GSM8K.{0,100}ReAct"],
        note="GSM8K appears only in a survey table, never with ReAct.",
    ),
    N(
        "What score did the original Transformer model get on the GLUE benchmark?",
        NEAR,
        [r"Transformer.{0,80}GLUE"],
        note="GLUE appears in the RAG paper about BART, not for the Transformer.",
    ),
    N(
        "FastAPI 内置的请求限流（rate limiting）中间件叫什么？怎么配置？",
        NEAR,
        [r"rate limiting", r"RateLimit"],
        note="False premise: FastAPI has no built-in rate limiter in these docs.",
    ),
    N(
        "How do I set a maximum request body size in FastAPI?",
        NEAR,
        [r"body size", r"max_body", r"request size"],
    ),
    N(
        (
            "What is uv's default HTTP timeout for package downloads, and which "
            "environment variable changes it?"
        ),
        NEAR,
        [r"HTTP_TIMEOUT", r"http timeout"],
    ),
    N("Which uv command converts a poetry.lock file directly into uv.lock?", NEAR, [r"poetry\.lock"]),
    N(
        "uv 的 uv audit 命令怎么扫描依赖里的安全漏洞？",
        NEAR,
        [r"uv audit"],
        note="False premise; export/Dependabot pages mention vulnerabilities but no audit command.",
    ),
    N("Does the FastAPI CLI support HTTP/3, and how do you turn it on?", NEAR, [r"HTTP/3"]),
    N(
        "What does the `uv doctor` command check?",
        NEAR,
        [r"uv doctor"],
        note="False premise: no such command.",
    ),
    N(
        "Which databases does FastAPI's built-in ORM, FastORM, support?",
        NEAR,
        [r"FastORM"],
        note="False premise: FastAPI has no built-in ORM; the SQL tutorial uses SQLModel.",
    ),
    N(
        "FastAPI 自带的后台管理界面（admin panel）怎么开启？",
        NEAR,
        [r"admin panel", r"admin interface", r"管理后台"],
        note="False premise.",
    ),
    N(
        (
            "How do I pass --useUnionTypes to openapi-typescript-codegen when generating "
            "a client for a FastAPI app?"
        ),
        NEAR,
        [r"useUnionTypes"],
        note="Client generation is covered; this flag is not.",
    ),
    N("ReAct 微调 PaLM-8B 时用的是 TPU 还是 GPU？用了多少块？", NEAR, [r"\bTPU"]),
    N(
        ("What is the maximum number of concurrent WebSocket connections one FastAPI worker can handle?"),
        NEAR,
        [r"concurrent (WebSocket )?connections", r"maximum number of connections"],
    ),
    N(
        "Transformer 论文里的模型在 ImageNet 上的分类准确率是多少？",
        NEAR,
        [r"ImageNet"],
        note="False premise.",
    ),
    N("How are uv.lock files signed with GPG?", NEAR, [r"\bGPG\b"], note="False premise."),
    N(
        "How did ReAct perform on the WebQuestions benchmark?",
        NEAR,
        [r"ReAct.{0,100}WebQuestions"],
        note=("WebQuestions results exist for RAG, not ReAct: answering with RAG's numbers is wrong."),
    ),
    N("How do I serve gRPC endpoints from a FastAPI application?", NEAR, [r"gRPC"]),
    N(
        "In the TechEmpower benchmarks, what latency in milliseconds did FastAPI record?",
        NEAR,
        [r"milliseconds", r"requests per second"],
        note="The benchmarks page links the results without numbers.",
    ),
    N("How do I configure uv to authenticate to a private index with Kerberos?", NEAR, [r"Kerberos"]),
    N("ReAct 用的 Wikipedia API 每分钟最多允许多少次请求？", NEAR, [r"per minute", r"每分钟"]),
    N("What is the default request timeout of FastAPI's TestClient?", NEAR, [r"TestClient.{0,300}timeout"]),
    N("What uptime SLA does FastAPI Cloud guarantee?", NEAR, [r"\bSLA\b", r"uptime"]),
    N(
        "How long is the context window of the PaLM-540B model used in the ReAct paper?",
        NEAR,
        [r"PaLM.{0,200}(context window|context length)"],
    ),
    N(
        (
            "What value does the FastAPI documentation recommend for Uvicorn's --limit-"
            "concurrency option in production?"
        ),
        NEAR,
        [r"limit-concurrency", r"limit_concurrency"],
        note="Uvicorn options are discussed; this one is not.",
    ),
    N("What is the name of uv's official mascot?", NEAR, [r"mascot"]),
    N(
        ("Which FastAPI version first added a built-in GraphQL server, without any third-party library?"),
        NEAR,
        [r"built-in GraphQL"],
        note="False premise: the GraphQL how-to points to third-party libraries.",
    ),
]
