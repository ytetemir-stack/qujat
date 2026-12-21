"""The National Bank directory of bank codes.

Copied from https://nationalbank.kz/ru/page/spravochnik-bik-rk-ps. Banks get renamed, so check ``BANKS_AS_OF``.
"""

from __future__ import annotations

from dataclasses import dataclass

BANKS_AS_OF = "2026-12-21"


@dataclass(frozen=True)
class Bank:
    code: str
    bic: str
    name: str


_BANKS = (
    Bank("009", "GCVPKZ2A", "НАО Государственная корпорация «Правительство для граждан»"),
    Bank("070", "KKMFKZ2A", "РГУ «Комитет государственного казначейства МФ РК»"),
    Bank("125", "NBRKKZKX", "РГУ Национальный Банк Республики Казахстан"),
    Bank("246", "HLALKZKZ", "АО «Исламский Банк «ADCB»"),
    Bank("432", "VTBAKZKZ", "ДО АО Банк ВТБ (Казахстан)"),
    Bank("435", "SHBKKZKA", "АО «Шинхан Банк Казахстан»"),
    Bank("550", "INEARUMM", "г.Москва Межгосударственный Банк"),
    Bank("551", "KSNVKZKA", "АО «Фридом Банк Казахстан»"),
    Bank("563", "KPSTKZKA", "АО «КАЗПОЧТА»"),
    Bank("601", "HSBKKZKX", "АО «Народный Банк Казахстана»"),
    Bank("700", "EABRKZKA", "ЕВРАЗИЙСКИЙ БАНК РАЗВИТИЯ"),
    Bank("715", "KCCJKZKK", "АО «Клиринговый центр KASE»"),
    Bank("719", "KMFBKZKK", "Акционерное общество «KMF Банк»"),
    Bank("722", "CASPKZKA", "АО «KASPI BANK»"),
    Bank("724", "MOKFKZKA", "Акционерное общество «Коммерческий Банк БиЭнКей»"),
    Bank("766", "CEDUKZKA", "АО «Центральный Депозитарий Ценных Бумаг»"),
    Bank("821", "KINCKZKA", "АО «Банк «Bank RBK»"),
    Bank("832", "CITIKZKA", "АО «Ситибанк Казахстан»"),
    Bank("849", "NURSKZKX", "АО «Нурбанк»"),
    Bank("856", "KCJBKZKX", "АО «Банк ЦентрКредит»"),
    Bank("885", "KZIBKZKA", "АО «ДБ «КАЗАХСТАН-ЗИРААТ ИНТЕРНЕШНЛ БАНК»"),
    Bank("886", "INLMKZKA", "АО «Home Credit Bank» (ДБ АО «ForteBank»)"),
    Bank("896", "ZAJSKZ22", "АО «Исламский банк «Заман-Банк»"),
    Bank("907", "DVKAKZKA", "АО «Банк Развития Казахстана»"),
    Bank("913", "BKCHKZKA", "АО ДБ «БАНК КИТАЯ В КАЗАХСТАНЕ»"),
    Bank("914", "BRKEKZKA", "АО «Bereke Bank» (дочерний банк Lesha Bank LLC (Public))"),
    Bank("927", "KICEKZKX", "АО «Казахстанская фондовая биржа»"),
    Bank("930", "ICBKKZKX", "АО «Торгово-промышленный Банк Китая в г. Алматы»"),
    Bank("948", "EURIKZKA", "АО «Евразийский Банк»"),
    Bank("949", "ATYNKZKA", "АО «Altyn Bank» (ДБ China Citic Bank Corporation Limited)"),
    Bank("965", "IRTYKZKA", "АО «ForteBank»"),
    Bank("972", "HCSKKZKA", "АО «Жилищный строительный сберегательный банк «Отбасы банк»"),
    Bank("998", "TSESKZKA", "АО «Alatau City Bank»"),
)

_BY_CODE = {b.code: b for b in _BANKS}
_BY_BIC = {b.bic: b for b in _BANKS}


def bank(code: str) -> Bank | None:
    """Find a bank by its three-digit code or its BIC."""
    key = code.strip().upper()
    return _BY_CODE.get(key) or _BY_BIC.get(key)
