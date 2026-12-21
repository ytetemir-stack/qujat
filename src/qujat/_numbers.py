"""IIN and BIN: 12 digits with a shared check digit.

Sources:
  IIN: order of the Minister of Internal Affairs No. 521, 29.06.2023, https://adilet.zan.kz/rus/docs/V2300032942
  BIN: order of the Minister of Justice No. 423, 27.06.2023, https://adilet.zan.kz/rus/docs/V2300032918
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from typing import Literal

from ._errors import InvalidDocument

_SEPARATORS = re.compile(r"[\s\u200b\u2060\ufeff-]+")
_SCIENTIFIC = re.compile(r"[0-9]+(?:[.,][0-9]+)?[eEеЕ]\+?[0-9]+")

_CENTURIES = {1: 1800, 2: 1800, 3: 1900, 4: 1900, 5: 2000, 6: 2000}

Sex = Literal["male", "female"]
Entity = Literal["resident", "nonresident", "joint_entrepreneur"]
Unit = Literal["head", "branch", "representative", "farm"]

_ENTITIES: dict[str, Entity] = {"4": "resident", "5": "nonresident", "6": "joint_entrepreneur"}
_UNITS: dict[str, Unit] = {"0": "head", "1": "branch", "2": "representative", "4": "farm"}


@dataclass(frozen=True)
class IIN:
    """A valid IIN. Everything except ``value`` is a hint and must not be used to reject a person."""

    value: str
    birth_date: dt.date | None
    sex: Sex | None
    foreign: bool

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class BIN:
    """A valid BIN. ``entity`` and ``unit`` are None for the values that the rules keep in reserve."""

    value: str
    year: int
    month: int
    entity: Entity | None
    unit: Unit | None

    def __str__(self) -> str:
        return self.value


def clean(text: str) -> str:
    """Drop spaces, hyphens and invisible characters that come with copied text."""
    return _SEPARATORS.sub("", text)


def check_digit(first11: str) -> int | None:
    """Return the 12th digit for the first 11, or None if such a number is never issued."""
    if not re.fullmatch(r"[0-9]{11}", first11):
        raise ValueError("expected exactly 11 digits")
    digits = [int(c) for c in first11]
    remainder = sum(d * w for d, w in zip(digits, range(1, 12), strict=True)) % 11
    if remainder == 10:
        remainder = sum(d * w for d, w in zip(digits, (3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2), strict=True)) % 11
    return None if remainder == 10 else remainder


def checksum_ok(value: str) -> bool:
    return check_digit(value[:11]) == int(value[11])


def _twelve_digits(text: str) -> str:
    value = clean(text)
    if not value:
        raise InvalidDocument("empty")
    if _SCIENTIFIC.fullmatch(value):
        raise InvalidDocument("scientific")
    value = re.sub(r"[.,]0+$", "", value)  # 900101300017.0: a spreadsheet column read as float
    if not re.fullmatch(r"[0-9]+", value):
        raise InvalidDocument("not_digits")
    # At most three zeros can lead a number: "00" is the year 2000 and the month starts with 0 or 1.
    if 9 <= len(value) < 12:
        padded = value.zfill(12)
        if checksum_ok(padded) and "01" <= padded[2:4] <= "12":
            raise InvalidDocument("lost_zeros", hint=padded)
    if len(value) != 12:
        raise InvalidDocument("length", expected=12, actual=len(value))
    if not checksum_ok(value):
        raise InvalidDocument("checksum")
    return value


def parse_iin(text: str) -> IIN:
    """Check an IIN and return it with hints, or raise :class:`InvalidDocument`.

    Only the check digit decides whether an IIN is valid. An IIN never changes, so real people live with numbers
    whose date or sex does not match their documents, and the Ministry of Internal Affairs says that refusing them
    is unlawful. When the date cannot be read, ``birth_date`` is None and the IIN is still valid.
    """
    value = _twelve_digits(text)
    if value[4] >= "4":  # the rules reserve 4-9 here for BIN, so that the two never collide
        raise InvalidDocument("is_bin")
    marker = int(value[6])
    century = _CENTURIES.get(marker)
    birth_date = None
    sex: Sex | None = None
    if century is not None:
        sex = "male" if marker % 2 else "female"
        try:
            birth_date = dt.date(century + int(value[:2]), int(value[2:4]), int(value[4:6]))
        except ValueError:
            pass
        if birth_date and birth_date > dt.date.today():
            birth_date = None
    return IIN(value, birth_date, sex, foreign=marker == 0)


def parse_bin(text: str) -> BIN:
    """Check a BIN and return what it says about the company, or raise :class:`InvalidDocument`."""
    value = _twelve_digits(text)
    if value[4] <= "3":
        raise InvalidDocument("is_iin")
    month = int(value[2:4])
    if not 1 <= month <= 12:
        raise InvalidDocument("month", month=value[2:4])
    year = 2000 + int(value[:2])
    if year > dt.date.today().year:
        year -= 100
    return BIN(value, year, month, _ENTITIES.get(value[4]), _UNITS.get(value[5]))
