import datetime as dt
import random

import pytest

import qujat
from qujat import InvalidDocument, check, check_digit, fake, parse_bin, parse_iin
from qujat._numbers import checksum_ok


def iin(first11: str) -> str:
    digit = check_digit(first11)
    assert digit is not None
    return f"{first11}{digit}"


def code(function, text):
    with pytest.raises(InvalidDocument) as error:
        function(text)
    return error.value.code


def test_check_digit_first_cycle():
    # 1*1 + 2*2 + 3*3 = 14, 14 mod 11 = 3
    assert check_digit("12300000000") == 3


def test_check_digit_second_cycle():
    # First cycle: 10*1 mod 11 = 10. Second: weight of the 10th digit is 1.
    assert check_digit("00000000010") == 1


def test_check_digit_never_issued():
    never = [n for n in range(100000) if check_digit(f"{n:011d}") is None]
    assert never
    assert code(parse_iin, f"{never[0]:011d}0") == "checksum"


@pytest.mark.parametrize("bad", ["1234567890", "123456789012", "1234567890a", "١٢٣٤٥٦٧٨٩٠١"])
def test_check_digit_needs_11_ascii_digits(bad):
    with pytest.raises(ValueError):
        check_digit(bad)


@pytest.mark.parametrize(
    ("first11", "born", "sex"),
    [
        ("85041210001", dt.date(1885, 4, 12), "male"),
        ("85041220001", dt.date(1885, 4, 12), "female"),
        ("85041230001", dt.date(1985, 4, 12), "male"),
        ("00022960001", dt.date(2000, 2, 29), "female"),
        ("85133930001", None, "male"),  # month 13
        ("99041250001", None, "male"),  # the year 2099
    ],
)
def test_iin_hints(first11, born, sex):
    result = parse_iin(iin(first11))
    assert (result.birth_date, result.sex, result.foreign) == (born, sex, False)


def test_iin_of_a_foreigner_is_valid():
    result = parse_iin(iin("85041200001"))
    assert result.foreign
    assert result.birth_date is None
    assert result.sex is None


def test_iin_errors():
    good = iin("85041210001")
    typo = good[:-1] + str((int(good[-1]) + 1) % 10)
    assert code(parse_iin, typo) == "checksum"
    assert code(parse_iin, "") == "empty"
    assert code(parse_iin, " \u00a0") == "empty"
    assert code(parse_iin, "85041210001A") == "not_digits"
    assert code(parse_iin, "²" * 12) == "not_digits"
    assert code(parse_iin, "123") == "length"
    assert code(parse_iin, "9.00101E+11") == "scientific"
    assert code(parse_iin, "9,00101E+11") == "scientific"


def test_what_the_official_check_digit_misses():
    # The weight of the 11th digit is 11, which is 0 modulo 11, so the first cycle ignores that digit completely.
    # Typos in other places are caught, except rare cases when only one of the two numbers needs the second cycle.
    rng = random.Random(7)
    missed = [0] * 12
    for _ in range(300):
        good = fake.iin(rng)
        for position in range(12):
            for digit in "0123456789".replace(good[position], ""):
                missed[position] += checksum_ok(good[:position] + digit + good[position + 1 :])
    share = [count / (300 * 9) for count in missed]
    assert share[10] > 0.85
    assert max(share[:10] + share[11:]) < 0.02


def test_spreadsheet_damage():
    good = iin("00041210001")
    with pytest.raises(InvalidDocument) as error:
        parse_iin(good.lstrip("0"))
    assert error.value.code == "lost_zeros"
    assert error.value.hint == good
    assert good in error.value.message("ru")
    assert parse_iin(f"{iin('85041210001')}.0").value == iin("85041210001")


def test_copied_spaces_and_hyphens():
    good = iin("85041210001")
    assert parse_iin(f" {good[:6]}-{good[6:]}\u200b\u00a0").value == good


def test_bin():
    result = parse_bin(iin("55064100002"))
    assert (result.year, result.month, result.entity, result.unit) == (1955, 6, "resident", "branch")
    assert parse_bin(iin("20015000001")).year == 2020
    assert parse_bin(iin("20015000001")).entity == "nonresident"
    assert parse_bin(iin("20016400001")).unit == "farm"


def test_bin_reserved_values_are_accepted():
    result = parse_bin(iin("20019900001"))
    assert (result.entity, result.unit) == (None, None)


def test_bin_and_iin_are_told_apart():
    assert code(parse_iin, iin("55064000001")) == "is_bin"
    assert code(parse_bin, iin("85041210001")) == "is_iin"
    assert code(parse_bin, iin("55134000001")) == "month"


def test_messages_exist_in_all_languages():
    from qujat._errors import _MESSAGES

    params = dict(expected=1, actual=2, hint="h", month="13", letters="Й")
    for messages in _MESSAGES.values():
        assert set(messages) == {"ru", "kk", "en"}
        for message in messages.values():
            assert message.format(**params)


@pytest.mark.parametrize("make", ["iin", "bin", "iban"])
def test_fakes_are_valid_and_belong_to_nobody(make):
    rng = random.Random(1)
    for _ in range(500):
        result = check(getattr(fake, make)(rng))
        assert result.ok
        assert result.kind == make
        if make == "iin":
            assert result.document.birth_date.year < 1900
        elif make == "bin":
            assert result.document.year < 1970
        else:
            assert qujat.bank(result.document.bank_code) is None
