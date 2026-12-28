"""Answer checks that need no LLM call: citations and refusals.

`check_citations` verifies that the [N] markers in an answer point at real
sources. It cannot tell whether a cited passage actually supports the
sentence — that needs a judge — but it does catch three cheap, common
failures: a citation number that matches no retrieved passage, an answer
that makes claims with no citations at all, and a reply that is only a
citation number with no answer around it.

`is_refusal` recognises the "not in the documents" answer the prompts
mandate. Together they give a free signal for "this answer did not work",
which is what lets auto mode escalate to the agent only when needed.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Phrases that signal an honest refusal. The system prompts mandate the
# first one, in English whatever the language of the question, precisely so
# that a refusal can be detected by string matching; the others catch close
# paraphrases.
_REFUSAL_MARKERS = (
    "don't have information",
    "do not have information",
    "no information about",
    "not covered in the provided documents",
    # Models sometimes refuse in the question's language despite the
    # instruction. Chinese questions are common here, so the usual Chinese
    # phrasings are recognised too; a refusal must not be scored as a failure
    # because of the language it was written in.
    "没有找到",
    "未找到",
    "找不到",
    "没有关于",
    "没有相关",
)

# A refusal opens the answer. Looking only at the opening keeps an answer
# that says "the documents do not cover X" halfway through a real answer
# from being mistaken for one.
_REFUSAL_WINDOW = 200


def is_refusal(answer: str) -> bool:
    """True when *answer* opens by saying the documents do not contain the answer."""
    opening = answer[:_REFUSAL_WINDOW].lower()
    return any(marker in opening for marker in _REFUSAL_MARKERS)


_CITATION = re.compile(r"\[(\d{1,3})\]")
# Code is skipped so that `items[0]` or `[1]` inside a snippet is not
# mistaken for a citation.
_CODE = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)


@dataclass(frozen=True)
class CitationCheck:
    """Result of checking one answer against its source list."""

    cited: list[int]    # distinct valid citation numbers, in order of first use
    invalid: list[int]  # distinct numbers that match no source
    bare: bool = False  # the reply is citation markers and nothing else

    @property
    def grounded(self) -> bool:
        """True when there is an answer, it cites a source, and every source exists."""
        return bool(self.cited) and not self.invalid and not self.bare

    def as_dict(self) -> dict:
        return {"cited": self.cited, "invalid": self.invalid, "grounded": self.grounded}


def check_citations(answer: str, n_sources: int) -> CitationCheck:
    """Classify every [N] in *answer* as valid (1..n_sources) or invalid."""
    cited: list[int] = []
    invalid: list[int] = []
    for match in _CITATION.finditer(_CODE.sub(" ", answer)):
        number = int(match.group(1))
        bucket = cited if 1 <= number <= n_sources else invalid
        if number not in bucket:
            bucket.append(number)
    return CitationCheck(cited=cited, invalid=invalid, bare=is_bare_citation(answer))


_CODE_SPLIT = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)
_MARKER = re.compile(r"[ \t]?\[\d{1,3}\]")


def strip_citations(text: str) -> str:
    """Remove [N] citation markers from *text*, leaving code untouched.

    A cited answer carried into the next turn as history keeps its markers,
    but every request numbers its own passages from [1]. Left in, "[2]" in
    the history and "[2]" in the new context name different passages, and the
    model starts correcting an answer that was never wrong.
    """
    parts = _CODE_SPLIT.split(text)
    # re.split with one capture group alternates text, code, text, code, ...
    return "".join(p if i % 2 else _MARKER.sub("", p) for i, p in enumerate(parts))


# Symbols that say nothing on their own outside code: Markdown marks, arrows
# and the shapes used as bullets.
_DECORATION = re.compile(r"[`>+|~=^\u2190-\u21ff\u25a0-\u25ff]")


def is_bare_citation(answer: str) -> bool:
    """True when *answer* is only citation markers, such as "[1]" or "[1][3].".

    Models occasionally name the right passage and stop there. The number is
    valid, so checking numbers alone would let an empty answer through. Code
    and symbols count as content, because "`->` [1]" can be a full answer.
    """
    parts = _CODE_SPLIT.split(answer)
    prose, markers = _MARKER.subn("", "\n".join(parts[::2]))
    code = "".join(parts[1::2]).strip("` \n")
    return markers > 0 and not code and not any(
        unicodedata.category(ch)[0] in "LNS" for ch in _DECORATION.sub("", prose)
    )
