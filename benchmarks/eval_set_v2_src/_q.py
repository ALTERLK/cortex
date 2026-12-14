"""Helpers for the v2 question drafts. Not imported by the package."""


def Q(category, question, answer, sources, evidence, history=None, difficulty=None, note=None):
    item = {
        "category": category,
        "question": question,
        "expected_answer": answer,
        "expected_sources": list(dict.fromkeys(sources)),
        "evidence": [{"source": s, "quote": q} for s, q in evidence],
    }
    if history:
        item["history"] = [{"role": r, "content": c} for r, c in history]
    if category == "unanswerable":
        item["answerable"] = False
    if difficulty:
        item["difficulty"] = difficulty
    if note:
        item["note"] = note
    return item


def EN(path):
    return [f"fastapi/en/{path}"]


def ZH(path):
    return [f"fastapi/zh/{path}"]


def EZ(path):
    return EN(path) + ZH(path)


def UV(path):
    return [f"uv/{path}"]


def P(name):
    return [f"papers/{name}.pdf"]
