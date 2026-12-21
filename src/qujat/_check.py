"""Check a value of any kind, and find such values in plain text."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Literal

from ._errors import InvalidDocument
from ._iban import IBAN, parse_iban
from ._numbers import BIN, IIN, checksum_ok, clean, parse_bin, parse_iin

Kind = Literal["iin", "bin", "iban"]

_PARSERS: dict[Kind, Callable[[str], IIN | BIN | IBAN]] = {"iin": parse_iin, "bin": parse_bin, "iban": parse_iban}

# IBAN goes first, otherwise the digits of an account could be taken for an IIN.
_IN_TEXT = re.compile(
    r"(?<![0-9A-Za-z])(?:(?P<iban>KZ[0-9]{2}(?:[ \u00a0]?[0-9A-Z]{4}){4})|(?P<number>[0-9]{12}))(?![0-9A-Za-z])",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Check:
    """The result of :func:`check`: either ``document`` or ``error`` is set."""

    text: str
    kind: Kind
    document: IIN | BIN | IBAN | None = None
    error: InvalidDocument | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


@dataclass(frozen=True)
class Found:
    """A number found in a text at ``text[start:end]``."""

    kind: Kind
    value: str
    start: int
    end: int


def detect(text: str) -> Kind:
    """Guess what the value was meant to be, even when it has mistakes."""
    value = clean(text)
    if re.match(r"[^\W\d_]", value):
        return "iban"
    digits = re.sub(r"[.,]0+$", "", value).zfill(12)
    return "bin" if digits[4] in "456789" else "iin"


def check(text: str, kind: Kind | None = None) -> Check:
    """Check one value without raising. The kind is detected if not given."""
    kind = kind or detect(text)
    try:
        return Check(text, kind, document=_PARSERS[kind](text))
    except InvalidDocument as error:
        return Check(text, kind, error=error)


def find(text: str) -> Iterator[Found]:
    """Find IIN, BIN and IBAN with correct check digits in a text.

    One random 12-digit number in eleven has a correct check digit too, so expect some extra matches among order
    numbers and the like.
    """
    for match in _IN_TEXT.finditer(text):
        kind: Kind
        if match["iban"]:
            kind = "iban"
            try:
                value = parse_iban(match["iban"]).value
            except InvalidDocument:
                continue
        else:
            value = match["number"]
            if not checksum_ok(value):
                continue
            kind = detect(value)
        yield Found(kind, value, match.start(), match.end())


def mask(text: str) -> str:
    """Replace everything :func:`find` finds with ``[IIN]``, ``[BIN]`` or ``[IBAN]``."""
    parts = []
    position = 0
    for found in find(text):
        parts += [text[position : found.start], f"[{found.kind.upper()}]"]
        position = found.end
    return "".join([*parts, text[position:]])
