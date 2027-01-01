"""Decide whether a catalogue query needs the V4 planner, before calling a model."""

import re
import unicodedata
from typing import Literal

RouteReason = Literal["single_intent", "comparison", "alias", "multiple_parts"]

_QUOTED = re.compile(
    r'"[^"\r\n]+"|“[^”\r\n]+”|「[^」\r\n]+」|『[^』\r\n]+』|‘[^’\r\n]+’'
    r"|(?<!\w)'[^'\r\n]+'(?!\w)"
)
_COMPARISON = re.compile(
    r"比较|对比|异同|差异|区别|"
    r"\b(?:compare|comparing|comparison|contrast|versus|vs|differences? between)\b"
)
_ALIAS = re.compile(
    r"[又亦也](?:被?称|名|叫)|别称|别名|曾用名|"
    r"\b(?:(?:also|formerly) (?:known as|called|named)|alias|a\.?k\.?a)\b"
)
_SEPARATOR = re.compile(
    r"\b(?:and|or|as well as)\b|[、;?。!]|以及|且|同时(?!期|代)|"
    r"(?<!共)和(?!平)|(?<![参授赋])与|或(?!许)|(?<![埃涉提触普])及(?!时)"
)
_DATE_RANGE = re.compile(
    r"\bbetween \d{1,4}(?:st|nd|rd|th)?(?: (?:bce?|a[.]?d|ce))? and "
    r"\d{1,4}(?:st|nd|rd|th)?\b"
)


def route_reason(query: str) -> RouteReason:
    """Keep a single lookup intact, irrespective of its length or place modifiers."""
    text = " ".join(unicodedata.normalize("NFKC", query).casefold().split())
    # Preserve a placeholder so that a conjunction between two names still counts.
    text = _QUOTED.sub(" name ", text)
    if _COMPARISON.search(text):
        return "comparison"
    if _ALIAS.search(text):
        return "alias"
    # A range is one constraint. In 与…有关, mask only the preposition, not a list
    # inside the noun phrase or a conjunction following an actual first subject.
    text = _DATE_RANGE.sub(" date ", text)
    text = re.sub(
        r"(^|寻找|查找|查阅|查询|搜索|检索|找出|列出|哪些|所有|有关的|找)\s*"
        r"[与和](?=[^,;?。!]+?(?:有关|相关|关联))", r"\1 ", text,
    )
    for match in _SEPARATOR.finditer(text):
        if re.search(r"\w", text[:match.start()]) and re.search(r"\w", text[match.end():]):
            return "multiple_parts"
    return "single_intent"
