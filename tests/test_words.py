import datetime as dt
import random
from decimal import Decimal

import pytest

from qujat import date_in_words, number_in_words, tenge_in_words


@pytest.mark.parametrize(
    ("number", "ru", "kk"),
    [
        (0, "ноль", "нөл"),
        (10, "десять", "он"),
        (12, "двенадцать", "он екі"),
        (21, "двадцать один", "жиырма бір"),
        (100, "сто", "жүз"),
        (1000, "одна тысяча", "бір мың"),
        (2001, "две тысячи один", "екі мың бір"),
        (11_000, "одиннадцать тысяч", "он бір мың"),
        (112_000, "сто двенадцать тысяч", "жүз он екі мың"),
        (1_000_000, "один миллион", "бір миллион"),
        (2_000_005, "два миллиона пять", "екі миллион бес"),
        (3_000_000_000, "три миллиарда", "үш миллиард"),
        (5_000_000_000_000, "пять триллионов", "бес триллион"),
    ],
)
def test_numbers(number, ru, kk):
    assert number_in_words(number) == ru
    assert number_in_words(number, "kk") == kk


def test_matches_num2words():
    num2words = pytest.importorskip("num2words").num2words
    rng = random.Random(5)
    numbers = [*range(2000), *(rng.randrange(10 ** rng.randint(4, 15)) for _ in range(3000))]
    for number in numbers:
        assert number_in_words(number) == num2words(number, lang="ru")
        assert number_in_words(number, "kk") == num2words(number, lang="kz")


@pytest.mark.parametrize("number", [-1, 10**15])
def test_number_range(number):
    with pytest.raises(ValueError):
        number_in_words(number)


def test_unknown_language():
    with pytest.raises(ValueError, match="lang"):
        number_in_words(1, "kz")
    with pytest.raises(ValueError, match="lang"):
        date_in_words(dt.date(2026, 1, 1), "kz")


def test_tenge():
    assert tenge_in_words("1250000.50") == "Один миллион двести пятьдесят тысяч тенге 50 тиын"
    assert tenge_in_words("1 250 000,5", "kk") == "Бір миллион екі жүз елу мың теңге 50 тиын"
    assert tenge_in_words(1000) == "Одна тысяча тенге"
    assert tenge_in_words("0.05") == "Ноль тенге 05 тиын"
    assert tenge_in_words(Decimal("1E+3")) == "Одна тысяча тенге"
    assert tenge_in_words("5.000") == "Пять тенге"
    assert tenge_in_words("999999999999999.99").endswith("девятьсот девяносто девять тенге 99 тиын")
    assert tenge_in_words(7, always_tiyn=True) == "Семь тенге 00 тиын"


def test_tenge_with_figures():
    assert tenge_in_words(1250, figures=True) == "1\u00a0250 (Одна тысяча двести пятьдесят тенге)"
    assert tenge_in_words("1250.07", "kk", figures=True) == "1\u00a0250,07 (Бір мың екі жүз елу теңге 07 тиын)"


@pytest.mark.parametrize(
    "amount",
    [
        "",
        "abc",
        "1.234",
        "-5",
        "1,250,000",
        "NaN",
        "Infinity",
        "1" + "0" * 15,
        "1e999999",
        "1e-999999",
        "1." + "0" * 40 + "1",
    ],
)
def test_bad_amounts(amount):
    with pytest.raises(ValueError):
        tenge_in_words(amount)


def test_float_is_refused():
    with pytest.raises(TypeError, match="float"):
        tenge_in_words(0.1)


def test_dates():
    assert date_in_words(dt.date(2026, 12, 21)) == "21 декабря 2026 года"
    assert date_in_words(dt.date(2023, 8, 25), "kk") == "2023 жылғы 25 тамыз"
