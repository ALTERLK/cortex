# Batch 06 — the four papers (PDF; quotes are matched against the text
# the ingest loader extracts, with line breaks and hyphenation normalised).
from _q import P, Q

T = P("attention-is-all-you-need")
R = P("retrieval-augmented-generation")
A = P("react-reasoning-and-acting")
S = P("rag-for-llms-survey")

ITEMS = [
    Q(
        "factual",
        (
            "What BLEU scores did the Transformer reach on the WMT 2014 English-to-German"
            " and English-to-French translation tasks?"
        ),
        (
            "28.4 BLEU on English-to-German, more than 2 BLEU above the previous best "
            "results including ensembles, and 41.8 BLEU on English-to-French, a new "
            "single-model state of the art."
        ),
        T,
        [
            (
                "papers/attention-is-all-you-need.pdf",
                "Our model achieves 28.4 BLEU on the WMT 2014 English-to-German translation task",
            ),
            ("papers/attention-is-all-you-need.pdf", "new single-model state-of-the-art BLEU score of 41.8"),
        ],
    ),
    Q(
        "factual",
        ("In the original RAG paper, how was Wikipedia split into the documents of the retrieval index?"),
        (
            "The December 2018 Wikipedia dump was split into disjoint 100-word chunks, "
            "about 21M documents in total, encoded with the DPR document encoder and "
            "searched with MIPS (FAISS)."
        ),
        R,
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                "we use the December 2018 dump. Each Wikipedia article is split into disjoint",
            ),
            (
                "papers/retrieval-augmented-generation.pdf",
                "100-word chunks, to make a total of 21M documents.",
            ),
        ],
    ),
    Q(
        "factual",
        ("Which three actions can a ReAct agent take in the Wikipedia API used for HotpotQA and FEVER?"),
        (
            "search[entity], which returns the first 5 sentences of the matching "
            "Wikipedia page (or similar entities); lookup[string], which returns the next"
            " sentence containing the string, like Ctrl+F; and finish[answer], which "
            "finishes the task with an answer."
        ),
        A,
        [
            (
                "papers/react-reasoning-and-acting.pdf",
                "interactive information retrieval: (1) search[entity], which returns the",
            ),
            (
                "papers/react-reasoning-and-acting.pdf",
                "(2) lookup[string], which would return the next sentence in the page",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "Transformer 论文里，为什么点积注意力要除以 √dk？",
        "因为 dk 较大时点积的数值会变得很大，把 softmax 推到梯度极小"
        "的区域；除以 √dk 进行缩放可以抵消这个影响。",
        T,
        [
            (
                "papers/attention-is-all-you-need.pdf",
                (
                    "We suspect that for large values of dk, the dot products grow large in "
                    "magnitude, pushing the softmax function into regions where it has extremely "
                    "small gradients"
                ),
            )
        ],
    ),
    Q(
        "crosslingual",
        "Transformer 用了几个注意力头？基础模型训练了多久？",
        "使用 h = 8 个并行注意力头。基础模型在 8 块 P100 GPU "
        "上训练 100,000 步，约 12 小时；大模型训练了 3.5 天。",
        T,
        [
            (
                "papers/attention-is-all-you-need.pdf",
                "In this work we employ h = 8 parallel attention layers, or heads.",
            ),
            (
                "papers/attention-is-all-you-need.pdf",
                "trained the base models for a total of 100,000 steps or 12 hours.",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "Transformer 为什么选用正弦位置编码，而不是学习得到的位置嵌入？",
        "两种方式实验结果几乎相同；选择正弦版本是因为它可能让模型外推到比训练时更长的序列。",
        T,
        [
            ("papers/attention-is-all-you-need.pdf", "versions produced nearly identical results"),
            (
                "papers/attention-is-all-you-need.pdf",
                (
                    "because it may allow the model to extrapolate to sequence lengths longer "
                    "than the ones encountered"
                ),
            ),
        ],
    ),
    Q(
        "crosslingual",
        "RAG 论文中 RAG-Sequence 和 RAG-Token 有什么区别？",
        (
            "RAG-Sequence 用同一篇检索到的文档生成整个输出序列；RAG-"
            "Token 在生成每个目标 token 时可以依据不同的文档，即不同 t"
            "oken"
            " 可以由不同文档负责。"
        ),
        R,
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                "The RAG-Sequence model uses the same retrieved document to generate",
            ),
            (
                "papers/retrieval-augmented-generation.pdf",
                "In the RAG-Token model we can draw a different latent document for each",
            ),
        ],
    ),
    Q(
        "crosslingual",
        "RAG 论文的 index hot-swapping 实验说明了什么？",
        (
            "说明非参数记忆可以在测试时直接替换来更新知识，而 T5、BART 这类纯"
            "参数模型需要再训练。用 2016 年索引回答 2016 年的世界领导人问"
            "题正确率"
            " 70%，2018 年索引对 2018 年领导人 68%，索引与年份不匹配时只有 12% 和 4%。"
        ),
        R,
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                (
                    "Index hot-swapping An advantage of non-parametric memory models like RAG is "
                    "that knowledge can be easily updated at test time."
                ),
            ),
            (
                "papers/retrieval-augmented-generation.pdf",
                (
                    "RAG answers 70% correctly using the 2016 index for 2016 world leaders and "
                    "68% using the 2018 index for 2018 world leaders."
                ),
            ),
        ],
    ),
    Q(
        "crosslingual",
        "ReAct 在 ALFWorld 和 WebShop 上比模仿学习和强化学习方法好多少？用了多少示例？",
        "成功率分别绝对提升 34% 和 10%，而且只用一到两个上下文示例做提示。",
        A,
        [
            (
                "papers/react-reasoning-and-acting.pdf",
                "an absolute success rate of 34% and 10% respectively, while being prompted with",
            ),
            ("papers/react-reasoning-and-acting.pdf", "only one or two in-context examples."),
        ],
    ),
    Q(
        "crosslingual",
        "RAG 综述把 RAG 的发展分成了哪几个阶段？",
        (
            "分为三个阶段：Naive RAG（朴素 RAG）、Advanced RA"
            "G（高级 RAG）和 Modular RAG（模块化 RAG）。Adva"
            "nced"
            " RAG 在朴素流程上加入检索前和检索后的优化策略。"
        ),
        S,
        [
            ("papers/rag-for-llms-survey.pdf", "the Naive RAG, the Advanced RAG, and the Modular RAG."),
            ("papers/rag-for-llms-survey.pdf", "it employs pre-retrieval and post-retrieval strate"),
        ],
    ),
    Q(
        "crosslingual",
        "RAG 综述里提到的 “Lost in the middle” 问题是什么？",
        "上下文过长时，LLM 像人一样倾向于只关注长文本的开头和结尾，而忽略中间"
        "部分；因此 RAG 系统需要对检索到的内容做进一步处理（上下文整理/压缩"
        "、重排）。",
        S,
        [
            (
                "papers/rag-for-llms-survey.pdf",
                (
                    "tends to only focus on the beginning and end of long texts, while forgetting"
                    " the middle portion."
                ),
            )
        ],
    ),
    Q(
        "followup",
        "What were its four required abilities?",
        ("Noise robustness, negative rejection, information integration and counterfactual robustness."),
        S,
        [
            (
                "papers/rag-for-llms-survey.pdf",
                (
                    "noise robustness, negative rejection, information integration, and "
                    "counterfactual robustness"
                ),
            )
        ],
        history=[
            ("user", "According to the RAG survey, what quality scores are used to evaluate RAG systems?"),
            (
                "assistant",
                (
                    "Three quality scores: context relevance, answer faithfulness and answer "
                    "relevance. The survey also lists four required abilities."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "那它在 HotpotQA 和 FEVER 上表现最好的是哪种组合？",
        "ReAct 与 CoT-SC 结合效果最好：HotpotQA 上最好的是 ReAct → CoT-SC，FEVER 上最好的是 CoT-SC → ReAct。",
        A,
        [
            (
                "papers/react-reasoning-and-acting.pdf",
                "method on HotpotQA and Fever are ReAct→ CoT-SC and CoT-SC→ ReAct respectively.",
            )
        ],
        history=[
            ("user", "ReAct 论文主要解决什么问题？"),
            (
                "assistant",
                "ReAct 让大模型交替生成推理轨迹和动作，例如通过 Wikipedia"
                " API 检索信息，以减少思维链推理中的幻觉和错误传播。",
            ),
        ],
    ),
    Q(
        "followup",
        "What generator did it use?",
        (
            "BART (BART-large), a pre-trained seq2seq model that conditions on the "
            "retrieved latent documents together with the input to generate the output."
        ),
        R,
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                (
                    "the input, and the seq2seq model (BART [32]) then conditions on these latent"
                    " documents together with"
                ),
            )
        ],
        history=[
            ("user", "What retriever does the original RAG paper use?"),
            (
                "assistant",
                (
                    "A Dense Passage Retriever (DPR): a bi-encoder whose query encoder retrieves "
                    "passages from a dense Wikipedia index with maximum inner product search."
                ),
            ),
        ],
    ),
    Q(
        "followup",
        "Which dropout rate did it use, and what about label smoothing?",
        (
            "Residual dropout with Pdrop = 0.1 for the base model, and label smoothing of"
            " value 0.1 during training (which hurts perplexity but improves accuracy and"
            " BLEU)."
        ),
        T,
        [
            ("papers/attention-is-all-you-need.pdf", "Pdrop = 0.1."),
            ("papers/attention-is-all-you-need.pdf", "we employed label smoothing of value"),
            ("papers/attention-is-all-you-need.pdf", "hurts perplexity"),
        ],
        history=[
            ("user", "How was the Transformer base model regularized during training?"),
            (
                "assistant",
                (
                    "The paper uses three kinds of regularization during training: residual "
                    "dropout and label smoothing among them."
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Both ReAct and the original RAG paper use Wikipedia as an external knowledge"
            " source. How does each access it?"
        ),
        (
            "RAG retrieves from a dense vector index of the December 2018 Wikipedia dump "
            "(21M 100-word chunks) with a DPR retriever and MIPS, then a BART generator "
            "conditions on the retrieved passages. ReAct instead interacts with a simple "
            "Wikipedia API through actions — search[entity], lookup[string] and "
            "finish[answer] — interleaved with reasoning traces."
        ),
        R + A,
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                "100-word chunks, to make a total of 21M documents.",
            ),
            ("papers/react-reasoning-and-acting.pdf", "interacting with a simple Wikipedia API"),
        ],
    ),
    Q(
        "multihop",
        (
            "How does the RAG survey's 'Retrieve-Read' description of Naive RAG relate to"
            " what the original RAG paper built?"
        ),
        (
            "The survey describes Naive RAG as a retrieve-then-read pipeline: index, "
            "retrieve, then generate. The original RAG paper is an early instance of this"
            " pattern: a DPR retriever (non-parametric memory over Wikipedia) feeding a "
            "BART generator (parametric memory), trained end to end."
        ),
        S + R,
        [
            (
                "papers/rag-for-llms-survey.pdf",
                "generation, which is also characterized as a “Retrieve-Read”",
            ),
            (
                "papers/retrieval-augmented-generation.pdf",
                (
                    "retriever (Dense Passage Retriever [26], henceforth DPR) provides latent "
                    "documents conditioned on"
                ),
            ),
        ],
    ),
    Q(
        "multihop",
        (
            "Which RAG survey evaluation ability corresponds to a RAG system correctly "
            "saying it doesn't know, and what technique from the survey's Advanced RAG "
            "addresses badly phrased queries?"
        ),
        (
            "Negative rejection: refraining from answering when the retrieved documents "
            "do not contain the needed knowledge. For badly phrased queries, Advanced RAG"
            " uses pre-retrieval optimisation such as query rewriting (e.g. the Rewrite-"
            "Retrieve-Read model, which refines queries with a rewriting module)."
        ),
        S,
        [
            (
                "papers/rag-for-llms-survey.pdf",
                (
                    "Negative Rejection assesses the model’s discernment in refraining from "
                    "responding when the retrieved documents do not contain the necessary "
                    "knowledge to answer a question."
                ),
            ),
            ("papers/rag-for-llms-survey.pdf", "Innovations such as the Rewrite-Retrieve-Read [7]model"),
        ],
    ),
    Q(
        "multihop",
        (
            "The Transformer paper and the RAG paper both build on encoder-decoder "
            "models. Which generator does RAG use, and what did the Transformer replace "
            "in such encoder-decoder architectures?"
        ),
        (
            "RAG uses BART, a pre-trained seq2seq (encoder-decoder) Transformer, as its "
            "generator. The Transformer replaced the recurrent and convolutional layers "
            "of encoder-decoder models with attention alone (self-attention)."
        ),
        T + R,
        [
            (
                "papers/retrieval-augmented-generation.pdf",
                (
                    "the input, and the seq2seq model (BART [32]) then conditions on these latent"
                    " documents together with"
                ),
            ),
            ("papers/attention-is-all-you-need.pdf", "based solely on attention mechanisms"),
        ],
    ),
]
