import random

import pytest

from qujat import InvalidDocument, bank, fake, iban_check_digits, parse_iban


# Both examples are from the National Bank resolution No. 207, appendix 2.
@pytest.mark.parametrize(("account", "digits"), [("1234564567891", "55"), ("1234565678902", "08")])
def test_official_examples(account, digits):
    assert iban_check_digits("123", account) == digits
    assert parse_iban(f"KZ{digits}123{account}").account == account


def test_swift_registry_example():
    result = parse_iban("kz86 125k zt50 0410 0100")
    assert result.value == "KZ86125KZT5004100100"
    assert result.printed == "KZ86 125K ZT50 0410 0100"
    assert result.bank and result.bank.bic == "NBRKKZKX"


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("", "empty"),
        ("DE89370400440532013000", "country"),
        ("KZ55123", "length"),
        ("KZ561231234564567891", "checksum"),
        ("КZ551231234564567891", "cyrillic"),  # the first letter is Cyrillic
        ("KZ5512O1234564567891", "bank_digits"),
        ("KZ55123123456456789O", "letters"),
        ("KZ55123123456456789²", "letters"),
    ],
)
def test_errors(text, code):
    with pytest.raises(InvalidDocument) as error:
        parse_iban(text)
    assert error.value.code == code


@pytest.mark.parametrize(("bank_code", "account"), [("12", "0" * 13), ("123", "0" * 12), ("123", "O" * 13)])
def test_check_digits_arguments(bank_code, account):
    with pytest.raises(ValueError):
        iban_check_digits(bank_code, account)


def test_matches_stdnum():
    iban = pytest.importorskip("stdnum.iban")
    rng = random.Random(3)
    for _ in range(300):
        value = fake.iban(rng)
        assert iban.is_valid(value)
        broken = value[:-1] + str((int(value[-1]) + 1) % 10)
        assert not iban.is_valid(broken)
        with pytest.raises(InvalidDocument):
            parse_iban(broken)


def test_bank_directory():
    assert bank("722") == bank("caspkzka")
    assert bank("000") is None
