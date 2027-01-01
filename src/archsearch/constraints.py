"""Conservative lexical checks for evidence used in catalogue answers."""

import re
from dataclasses import dataclass
from itertools import pairwise

from archsearch.routing import route_reason
from archsearch.search import tokenize

_HAN = re.compile(r"[\u3400-\u9fff]")
_COMMON = frozenset(
    "a an the find search for show me list give where what are is was were can you "
    "with in of at from on near to as that which and or also called known named "
    "site sites place places related associated facility facilities structures".split()
)


def _stem(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and not word.endswith(("ss", "us", "is")):
        return word.removesuffix("s")
    return word


def _terms(text: str, han: bool) -> set[str]:
    if han:
        return {w for w in tokenize(text) if _HAN.search(w) and len(w) <= 2}
    return {_stem(w) for w in tokenize(text) if w not in _COMMON and not _HAN.search(w)}


def _aliases(text: str, han: bool) -> tuple[str, ...]:
    if han:
        parts = re.split(r"[又亦也](?:被?称为?|名|叫)|别称|别名|曾用名", text, maxsplit=1)
        if len(parts) == 2 and not parts[0]:
            parts = parts[1].rsplit("的", 1)
    else:
        text = re.sub(r"^(?:find|search for|show me|locate)\s+", "", text, flags=re.I)
        parts = re.split(
            r"\b(?:(?:also|formerly) (?:known as|called|named)|alias|a\.?k\.?a\.?)\s+",
            text, maxsplit=1, flags=re.I,
        )
    names = (part.strip(" ,，.。?？「」“”\"'") for part in parts)
    return tuple(name for name in names if name and (
        _HAN.search(name) or _terms(name, False)
    ))


def _phrases(text: str) -> set[tuple[str, str]]:
    return {
        (_stem(a), _stem(b))
        for sentence in re.split(r"[.!?;。！？；\n]", text)
        for a, b in pairwise(tokenize(sentence))
        if a not in _COMMON and b not in _COMMON and a not in {"ancient", "modern"}
    }


@dataclass(frozen=True)
class Constraints:
    """Check one source at a time. Separate places cannot jointly satisfy an AND."""

    clauses: list[set[str]]
    han: bool
    location: set[str]
    aliases: tuple[str, ...] = ()
    compounds: frozenset[tuple[str, str]] = frozenset()

    @classmethod
    def parse(cls, text: str) -> "Constraints":
        reason = route_reason(text)
        han = bool(_HAN.search(text))
        if reason == "comparison" or re.search(r"\bor\b|或者|或", text, re.I):
            return cls([], han, set())
        if han:
            text = re.sub(r"^(?:寻找|查找|列出|搜索|检索)?[与和]?", "", text)
            text = re.sub(r"(?:有关|相关)?的(?:地点|遗址)[？?]?$", "", text)
        if reason == "alias":
            return cls([], han, set(), aliases=_aliases(text, han))
        parts = [text]
        if reason == "multiple_parts":
            parts = re.split(r"\band\b|[,、]|以及|[与和]", text, flags=re.I)
            if han:
                # Keep shared qualifiers as their own terms, without producing
                # bigrams that cross a grammatical boundary such as 罗马的浴场.
                parts = [re.sub(r"^(?:位于|在|带有|带)", "", word)
                         for part in parts for word in part.split("的")]
        clauses = [_terms(part, han) for part in parts]
        # A common word such as "North" is insufficient to establish a location.
        location = set()
        if not han:
            for name in re.findall(r"\b(?:in|at|near|from) ((?:[A-Z][\w'-]* *)+)", text):
                location.update(_terms(name, False))
        compounds = frozenset(
            pair for part in parts for pair in _phrases(part)
            if not han and len(parts) > 1
        )
        return cls([group for group in clauses if group], han, location, compounds=compounds)

    def missing(self, source: str, *, title: str = "") -> str | None:
        """Return a search focus for weak evidence, never a relevance judgment."""
        terms = set().union(*self.clauses)
        words = _terms(source, self.han) | _terms(title, self.han)
        if self.aliases:
            for alias in self.aliases:
                pattern = re.escape(alias)
                if not _HAN.search(alias):
                    pattern = r"\b" + pattern + r"\b"
                if re.search(pattern, title, re.I) or re.search(pattern, source, re.I):
                    return None
            return self.aliases[0]
        # Do not infer a mismatch from untranslatable text or a one-word lookup.
        if not words:
            return None
        if not self.location <= words:
            return " ".join(sorted(self.location))
        if len(terms) < 2:
            return None
        if self.han:
            words.update(_HAN.findall(title + source))
        for clause in self.clauses:
            if not clause.intersection(words):
                return " ".join(sorted(clause))
            # Shared attributes ("ancient", "at Rome") do not establish the
            # presence of a missing feature. Check each joined phrase separately.
            if len(self.clauses) > 1 and not clause <= words:
                return " ".join(sorted(clause - words))
        if self.compounds:
            # An address containing "Road" and a separate police "Station" do not
            # establish the compound "road station". Never bridge title and body.
            absent = self.compounds - _phrases(title) - _phrases(source)
            if absent:
                return " ".join(min(absent))
        # Short noun phrases need all their qualifiers. Longer queries allow
        # paraphrases but still need a majority of the content terms.
        if not self.han and not terms <= words and (
            len(terms) <= 3 or 2 * len(terms & words) <= len(terms)
        ):
            return " ".join(sorted(terms - words))
        return None
