"""Kazakhstan paperwork: IIN, BIN, IBAN, tenge amounts and dates in words."""

from . import fake
from ._banks import BANKS_AS_OF, Bank, bank
from ._check import Check, Found, check, detect, find, mask
from ._errors import InvalidDocument
from ._iban import IBAN, iban_check_digits, parse_iban
from ._numbers import BIN, IIN, check_digit, parse_bin, parse_iin
from ._version import __version__
from ._words import date_in_words, number_in_words, tenge_in_words

__all__ = [
    "BANKS_AS_OF",
    "BIN",
    "IBAN",
    "IIN",
    "Bank",
    "Check",
    "Found",
    "InvalidDocument",
    "__version__",
    "bank",
    "check",
    "check_digit",
    "date_in_words",
    "detect",
    "fake",
    "find",
    "iban_check_digits",
    "mask",
    "number_in_words",
    "parse_bin",
    "parse_iban",
    "parse_iin",
    "tenge_in_words",
]
