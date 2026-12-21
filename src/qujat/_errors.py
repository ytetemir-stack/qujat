"""The one exception of the package and its messages in three languages."""

from __future__ import annotations

from typing import Literal

Lang = Literal["ru", "kk", "en"]

_MESSAGES: dict[str, dict[Lang, str]] = {
    "empty": {
        "ru": "пустое значение",
        "kk": "мән бос",
        "en": "the value is empty",
    },
    "not_digits": {
        "ru": "в номере должны быть только цифры",
        "kk": "нөмірде тек цифрлар болуы керек",
        "en": "the number must contain digits only",
    },
    "length": {
        "ru": "должно быть {expected} знаков, а здесь {actual}",
        "kk": "{expected} таңба болуы керек, мұнда {actual}",
        "en": "expected {expected} characters, got {actual}",
    },
    "lost_zeros": {
        "ru": "пропали нули в начале (так делает Excel), вероятно, это {hint}",
        "kk": "басындағы нөлдер жоғалған (Excel осылай істейді), дұрысы {hint} болуы мүмкін",
        "en": "leading zeros are missing (Excel does this), probably {hint}",
    },
    "scientific": {
        "ru": "Excel превратил номер в число вида 9E+11, цифры потеряны, нужен исходный номер",
        "kk": "Excel нөмірді 9E+11 түріндегі санға айналдырған, бастапқы нөмір қажет",
        "en": "Excel turned the number into 9E+11 notation, digits are lost, the original is needed",
    },
    "checksum": {
        "ru": "не сходится контрольный разряд, в номере опечатка",
        "kk": "бақылау разряды сәйкес емес, нөмірде қате бар",
        "en": "the check digit does not match, there is a typo in the number",
    },
    "is_bin": {
        "ru": "это БИН организации, а не ИИН",
        "kk": "бұл ЖСН емес, ұйымның БСН-і",
        "en": "this is a company BIN, not an IIN",
    },
    "is_iin": {
        "ru": "это ИИН человека, а не БИН",
        "kk": "бұл БСН емес, жеке тұлғаның ЖСН-і",
        "en": "this is a personal IIN, not a BIN",
    },
    "month": {
        "ru": "в БИН нет такого месяца регистрации: {month}",
        "kk": "БСН-де мұндай тіркеу айы жоқ: {month}",
        "en": "the BIN has an impossible registration month: {month}",
    },
    "country": {
        "ru": "казахстанский счёт начинается с KZ",
        "kk": "қазақстандық шот KZ әріптерінен басталады",
        "en": "a Kazakhstan account starts with KZ",
    },
    "cyrillic": {
        "ru": "русские или казахские буквы вместо латинских: {letters}",
        "kk": "латын әріптерінің орнында кирилл әріптері тұр: {letters}",
        "en": "Cyrillic letters instead of Latin ones: {letters}",
    },
    "bank_digits": {
        "ru": "после KZ должны идти пять цифр: две контрольные и три цифры кода банка",
        "kk": "KZ-тен кейін бес цифр болуы керек: екі бақылау цифры және банктің үш цифрлық коды",
        "en": "KZ must be followed by five digits: two check digits and a three-digit bank code",
    },
    "letters": {
        "ru": "в счёте не бывает таких символов: {letters} (буквы I, O и Q запрещены правилами Нацбанка)",
        "kk": "шотта мұндай таңбалар болмайды: {letters} (I, O, Q әріптеріне Ұлттық Банк қағидалары тыйым салады)",
        "en": "characters not allowed in an account: {letters} (National Bank rules exclude I, O and Q)",
    },
}


class InvalidDocument(ValueError):
    """Raised when a number is wrong.

    ``code`` is a stable machine-readable reason, ``hint`` is the probably intended value, if there is one.
    """

    def __init__(self, code: str, *, hint: str | None = None, **params: object) -> None:
        self.code = code
        self.hint = hint
        self._params = {"hint": hint, **params}
        super().__init__(self.message("en"))

    def message(self, lang: Lang = "ru") -> str:
        """Explain the problem in Russian, Kazakh or English."""
        return _MESSAGES[self.code][lang].format(**self._params)
