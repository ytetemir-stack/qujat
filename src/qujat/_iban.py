"""Kazakhstan bank accounts (IBAN, also called IIK).

Source: National Bank resolution No. 207, 31.08.2016, appendices 1 and 2, https://nationalbank.kz/file/download/2146
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ._banks import Bank, bank
from ._errors import InvalidDocument
from ._numbers import clean


@dataclass(frozen=True)
class IBAN:
    """A valid Kazakhstan IBAN."""

    value: str

    @property
    def bank_code(self) -> str:
        return self.value[4:7]

    @property
    def account(self) -> str:
        return self.value[7:]

    @property
    def bank(self) -> Bank | None:
        """The bank from the National Bank directory, or None if the code is not in it."""
        return bank(self.bank_code)

    @property
    def printed(self) -> str:
        """The form for paper documents: groups of four."""
        return " ".join(self.value[i : i + 4] for i in range(0, 20, 4))

    def __str__(self) -> str:
        return self.value


def _remainder(value: str) -> int:
    return int("".join(str(int(c, 36)) for c in value[4:] + value[:4])) % 97


def iban_check_digits(bank_code: str, account: str) -> str:
    """Return the two check digits for a bank code (3 digits) and an account number (13 characters)."""
    if not re.fullmatch(r"[0-9]{3}", bank_code):
        raise ValueError("a bank code is exactly 3 digits")
    if not re.fullmatch(r"[0-9A-HJ-NPR-Z]{13}", account):
        raise ValueError("an account number is exactly 13 digits or capital Latin letters except I, O and Q")
    return f"{98 - _remainder('KZ00' + bank_code + account):02d}"


def parse_iban(text: str) -> IBAN:
    """Check a Kazakhstan IBAN, or raise :class:`InvalidDocument`."""
    value = clean(text).upper()
    if not value:
        raise InvalidDocument("empty")
    cyrillic = re.findall(r"[\u0400-\u04ff]", value)
    if cyrillic:
        raise InvalidDocument("cyrillic", letters=" ".join(dict.fromkeys(cyrillic)))
    if not value.startswith("KZ"):
        raise InvalidDocument("country")
    if len(value) != 20:
        raise InvalidDocument("length", expected=20, actual=len(value))
    if not re.fullmatch(r"[0-9]{5}", value[2:7]):
        raise InvalidDocument("bank_digits")
    bad = re.findall(r"[^0-9A-HJ-NPR-Z]", value[7:])
    if bad:
        raise InvalidDocument("letters", letters=" ".join(dict.fromkeys(bad)))
    if _remainder(value) != 1:
        raise InvalidDocument("checksum")
    return IBAN(value)
