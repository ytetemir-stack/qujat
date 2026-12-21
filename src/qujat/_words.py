"""Numbers, tenge amounts and dates the way Kazakhstan documents spell them.

Sources:
  Amounts: National Bank resolution No. 208, 31.08.2016, on payment documents: the amount is given in figures and in
           words, tiyn stay in figures, and are left out if the amount has none. https://nationalbank.kz/file/download/2128
  Dates:   documentation rules No. 236, 25.08.2023, item 21: day and year in figures, month in words, for legal and
           financial documents. https://adilet.zan.kz/rus/docs/V2300033339
"""

from __future__ import annotations

import datetime as dt
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from typing import Literal

WordsLang = Literal["ru", "kk"]

MAX_NUMBER = 10**15 - 1

_RU_UNITS = ["", "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
_RU_TEENS = [
    "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать",
    "пятнадцать", "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать",
]  # fmt: skip
_RU_TENS = [
    "", "", "двадцать", "тридцать", "сорок", "пятьдесят", "шестьдесят", "семьдесят", "восемьдесят", "девяносто",
]  # fmt: skip
_RU_HUNDREDS = [
    "", "сто", "двести", "триста", "четыреста", "пятьсот", "шестьсот", "семьсот", "восемьсот", "девятьсот",
]  # fmt: skip
_RU_SCALES = [
    ("", "", ""),
    ("тысяча", "тысячи", "тысяч"),
    ("миллион", "миллиона", "миллионов"),
    ("миллиард", "миллиарда", "миллиардов"),
    ("триллион", "триллиона", "триллионов"),
]

_KK_UNITS = ["", "бір", "екі", "үш", "төрт", "бес", "алты", "жеті", "сегіз", "тоғыз"]
_KK_TENS = ["", "он", "жиырма", "отыз", "қырық", "елу", "алпыс", "жетпіс", "сексен", "тоқсан"]
_KK_SCALES = ["", "мың", "миллион", "миллиард", "триллион"]

_RU_MONTHS = [
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
]  # fmt: skip
_KK_MONTHS = [
    "қаңтар", "ақпан", "наурыз", "сәуір", "мамыр", "маусым",
    "шілде", "тамыз", "қыркүйек", "қазан", "қараша", "желтоқсан",
]  # fmt: skip


def _check_lang(lang: str) -> None:
    if lang not in ("ru", "kk"):
        raise ValueError(f"lang must be 'ru' or 'kk', got {lang!r}")


def _groups(number: int) -> list[tuple[int, int]]:
    """Split into (scale, three-digit group) from the largest, skipping empty groups."""
    parts = []
    scale = 0
    while number:
        number, group = divmod(number, 1000)
        if group:
            parts.append((scale, group))
        scale += 1
    return parts[::-1]


def _ru_plural(number: int, forms: tuple[str, str, str]) -> str:
    if number % 100 in range(11, 15):
        return forms[2]
    if number % 10 == 1:
        return forms[0]
    return forms[1] if number % 10 in (2, 3, 4) else forms[2]


def _ru_group(group: int, scale: int) -> list[str]:
    hundreds, rest = divmod(group, 100)
    words = [_RU_HUNDREDS[hundreds]]
    if 10 <= rest < 20:
        words.append(_RU_TEENS[rest - 10])
    else:
        tens, units = divmod(rest, 10)
        feminine = {1: "одна", 2: "две"} if scale == 1 else {}  # "тысяча" is feminine
        words += [_RU_TENS[tens], feminine.get(units, _RU_UNITS[units])]
    return [*words, _ru_plural(group, _RU_SCALES[scale])]


def _kk_group(group: int, scale: int) -> list[str]:
    hundreds, rest = divmod(group, 100)
    tens, units = divmod(rest, 10)
    words = []
    if hundreds:
        words += [_KK_UNITS[hundreds] if hundreds > 1 else "", "жүз"]
    return [*words, _KK_TENS[tens], _KK_UNITS[units], _KK_SCALES[scale]]


def number_in_words(number: int, lang: WordsLang = "ru") -> str:
    """Spell a whole number from 0 to 999 trillion: 21 is "двадцать один" or "жиырма бір"."""
    _check_lang(lang)
    if not 0 <= number <= MAX_NUMBER:
        raise ValueError(f"the number must be from 0 to {MAX_NUMBER}")
    if number == 0:
        return "ноль" if lang == "ru" else "нөл"
    spell = _ru_group if lang == "ru" else _kk_group
    return " ".join(word for scale, group in _groups(number) for word in spell(group, scale) if word)


def _to_tiyn(amount: int | str | Decimal) -> int:
    if isinstance(amount, float):
        raise TypeError("float cannot hold money exactly, pass a str, an int or a Decimal")
    if isinstance(amount, str):
        amount = "".join(amount.split()).replace(",", ".")
    try:
        value = Decimal(amount)
    except InvalidOperation:
        raise ValueError(f"not an amount: {amount!r}") from None
    if not value.is_finite():
        raise ValueError(f"not an amount: {amount!r}")
    if value < 0:
        raise ValueError("the amount must not be negative")
    if value >= MAX_NUMBER + 1:
        raise ValueError(f"the amount must be at most {MAX_NUMBER}")
    # Fraction is exact, while Decimal arithmetic would round long inputs to 28 digits.
    if value and value.adjusted() < -2 or (tiyn := Fraction(value) * 100).denominator != 1:
        raise ValueError("an amount has at most two decimal places")
    return tiyn.numerator


def tenge_in_words(
    amount: int | str | Decimal,
    lang: WordsLang = "ru",
    *,
    figures: bool = False,
    always_tiyn: bool = False,
) -> str:
    """Spell an amount for a contract, an invoice or a payment order.

    >>> tenge_in_words("1250000.50")
    'Один миллион двести пятьдесят тысяч тенге 50 тиын'
    >>> tenge_in_words(125450, "kk")
    'Жүз жиырма бес мың төрт жүз елу теңге'

    ``figures`` puts the amount in figures in front and the words in brackets. ``always_tiyn`` writes "00 тиын" too.
    """
    whole, tiyn = divmod(_to_tiyn(amount), 100)
    words = number_in_words(whole, lang)
    text = f"{words[0].upper()}{words[1:]} {'тенге' if lang == 'ru' else 'теңге'}"
    show_tiyn = bool(tiyn) or always_tiyn
    if show_tiyn:
        text += f" {tiyn:02d} тиын"
    if not figures:
        return text
    number = f"{whole:,}".replace(",", "\u00a0")  # no-break space, so that a line never splits the amount
    return f"{number},{tiyn:02d} ({text})" if show_tiyn else f"{number} ({text})"


def date_in_words(day: dt.date, lang: WordsLang = "ru") -> str:
    """Write a date for a legal or financial document: "21 декабря 2026 года", "2026 жылғы 21 желтоқсан"."""
    _check_lang(lang)
    if lang == "ru":
        return f"{day.day} {_RU_MONTHS[day.month - 1]} {day.year} года"
    return f"{day.year} жылғы {day.day} {_KK_MONTHS[day.month - 1]}"
