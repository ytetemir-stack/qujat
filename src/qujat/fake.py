"""Numbers for tests that pass the checks but cannot belong to anyone.

IIN:  the person was born in the 19th century.
BIN:  registered in 1950-1969, long before BIN existed.
IBAN: bank code 123, which the National Bank uses in its own examples and gave to no bank.
"""

from __future__ import annotations

import datetime as dt
import random

from ._iban import iban_check_digits
from ._numbers import check_digit


def _finish(prefix: str, rng: random.Random) -> str:
    while True:
        first11 = prefix + "".join(rng.choices("0123456789", k=11 - len(prefix)))
        digit = check_digit(first11)
        if digit is not None:
            return f"{first11}{digit}"


def iin(rng: random.Random | None = None) -> str:
    """Return a made-up IIN."""
    rng = rng or random.Random()
    born = dt.date(1800, 1, 1) + dt.timedelta(days=rng.randrange(36500))
    digits = born.isoformat().replace("-", "")[2:]  # Windows cannot format %y before 1900
    return _finish(f"{digits}{rng.choice('12')}", rng)


def bin(rng: random.Random | None = None) -> str:
    """Return a made-up BIN of a resident company."""
    rng = rng or random.Random()
    return _finish(f"{rng.randint(50, 69)}{rng.randint(1, 12):02d}40", rng)


def iban(rng: random.Random | None = None) -> str:
    """Return a made-up IBAN."""
    rng = rng or random.Random()
    account = "".join(rng.choices("0123456789", k=13))
    return f"KZ{iban_check_digits('123', account)}123{account}"
