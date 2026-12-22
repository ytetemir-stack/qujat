# qujat 🇰🇿

![qujat: IIN, BIN, IBAN and tenge in words for Python](docs/media/cover-en.jpg)

[![CI](https://github.com/ytetemir-stack/qujat/actions/workflows/ci.yml/badge.svg)](https://github.com/ytetemir-stack/qujat/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**English** · [Русский](README.ru.md)

Kazakhstan paperwork for Python (*құжат* means "document" in Kazakh).

- 🪪 **IIN, BIN and IBAN** checks that explain what is wrong in Russian, Kazakh or English
- 💸 **Tenge amounts in words** in Kazakh and Russian, in the form the National Bank asks for
- 📅 **Dates** for legal documents in both languages
- 📊 **CSV columns**: checks a whole table and recognises the damage done by Excel
- 🕵️ **Finds and masks** the numbers in plain text, for logs and exports
- 📦 **Zero dependencies**, typed (`py.typed`), Python 3.10+, library and `qujat` command

## Demo

[![Watch the video (28 s)](docs/media/qujat-demo-en.gif)](docs/media/qujat-demo-en.mp4)

[Watch the video (28 s)](docs/media/qujat-demo-en.mp4)

<p>
  <a href="docs/media/check-en.jpg"><img src="docs/media/check-en.jpg" width="49%" alt="qujat check finds a Cyrillic letter in an IBAN"></a>
  <a href="docs/media/csv-en.jpg"><img src="docs/media/csv-en.jpg" width="49%" alt="qujat csv finds numbers damaged by Excel"></a>
</p>

<sub>The output of the commands is real; the terminal window is drawn. All names and numbers are made up. More screens: <a href="docs/media/words-en.jpg">amounts in words</a>, <a href="docs/media/mask-en.jpg">masking</a>.</sub>

## Install

```bash
pip install git+https://github.com/ytetemir-stack/qujat
```

## Usage

All numbers below are made up by `qujat fake` and belong to nobody.

```python
>>> import datetime, qujat

>>> qujat.tenge_in_words("1250000.50")
'Один миллион двести пятьдесят тысяч тенге 50 тиын'
>>> qujat.tenge_in_words(125450, "kk")
'Жүз жиырма бес мың төрт жүз елу теңге'
>>> qujat.date_in_words(datetime.date(2026, 12, 21), "kk")
'2026 жылғы 21 желтоқсан'

>>> company = qujat.parse_bin("541040872448")
>>> company.entity, company.unit, company.year, company.month
('resident', 'head', 1954, 10)

>>> qujat.parse_iban("KZ86 125K ZT50 0410 0100").bank.bic
'NBRKKZKX'

>>> result = qujat.check("519228510")
>>> result.ok, result.error.code, result.error.hint
(False, 'lost_zeros', '000519228510')
>>> result.error.message("en")
'leading zeros are missing (Excel does this), probably 000519228510'

>>> qujat.mask("Счёт KZ041231872446700847, ИИН 240210124461")
'Счёт [IBAN], ИИН [IIN]'

```

`parse_iin`, `parse_bin` and `parse_iban` raise `InvalidDocument` (a `ValueError`) with a stable `code`, a `hint` and a `message(lang)`. `check` never raises for a bad number and detects the kind by itself. Money is accepted as `str`, `int` or `Decimal`. A `float` is refused, because it cannot hold tiyn exactly.

## Command line

```console
$ qujat check 541040872448 КZ041231872446700847
✓ BIN  541040872448  registered: 1954-10, entity: resident, unit: head
✗ IBAN КZ041231872446700847  русские или казахские буквы вместо латинских: К

$ qujat words 1250000.50 --figures
1 250 000,50 (Бір миллион екі жүз елу мың теңге 50 тиын)
1 250 000,50 (Один миллион двести пятьдесят тысяч тенге 50 тиын)

$ qujat csv clients.csv --column ИИН -o checked.csv
$ qujat mask server.log > clean.log
$ qujat fake iin -n 100        # test data
```

`check` exits with 1 if any number is bad. To keep real numbers out of the shell history, use `qujat check -` and pass them through stdin.

## What the rules really say

The library follows the official texts, and some of them are surprising.

**A valid IIN may have the "wrong" birth date or sex.** Many validators reject an IIN if its first digits are not a real date or its 7th digit is not 1 to 6. The [current rules][iin] define only the check digit, foreigners [get 0][wiki] as the 7th digit, and the Ministry of Internal Affairs [said][mvd] that refusing people over such a mismatch is unlawful and only the check digit should be compared. So in `qujat` the birth date and the sex are hints that may be `None`, never a reason for an error.

**The check digit of IIN and BIN ignores the 11th digit.** Its weight is 11 and the sum is taken modulo 11, so the first cycle multiplies this digit by zero. About 9 out of 10 typos in that place go unnoticed, against about 1.6% elsewhere (measured on 5,000 made-up numbers). A correct check digit does not prove that a number exists.

**The letters I, O and Q never appear in a Kazakhstan IBAN.** The [National Bank rules][iban] exclude them. `qujat` reports them, along with Cyrillic letters that look like Latin ones.

**Tiyn are written in figures.** The [payment rules][pay] ask for the amount in words with tiyn in figures, and without tiyn if there are none. Use `always_tiyn=True` where "00 тиын" is expected.

| What | Source |
|---|---|
| IIN | [Order No. 521 of the Minister of Internal Affairs, 29.06.2023][iin] |
| BIN | [Order No. 423 of the Minister of Justice, 27.06.2023][bin] |
| IBAN | [National Bank resolution No. 207, 31.08.2016][iban] |
| Amounts | [National Bank resolution No. 208, 31.08.2016][pay], the 24.09.2019 edition |
| Dates | [Documentation rules No. 236, 25.08.2023][dates], item 21 |
| Bank codes | [National Bank directory][banks], copied on 21.12.2026 |

## Limits

- It checks the form of a number. It does not ask any registry whether the person, the company or the account exists.
- `find` and `mask` take any 12 digits with a correct check digit, which is about one random number in eleven. Numbers with typos are not masked.
- The bank directory is a copy. `qujat.BANKS_AS_OF` tells its date.

## Development

```bash
pip install -e .[dev]
pytest
ruff check . && ruff format --check . && mypy
```

The tests compare number spelling with `num2words` and IBAN with `python-stdnum`, use the examples from the official rules, and run the code in this file.

## License

MIT. Not affiliated with any government body or bank.

[iin]: https://adilet.zan.kz/rus/docs/V2300032942
[bin]: https://adilet.zan.kz/rus/docs/V2300032918
[iban]: https://nationalbank.kz/file/download/2146
[pay]: https://nationalbank.kz/file/download/2128
[dates]: https://adilet.zan.kz/rus/docs/V2300033339
[banks]: https://nationalbank.kz/ru/page/spravochnik-bik-rk-ps
[mvd]: https://www.zakon.kz/redaktsiia-zakonkz/4964361-v-mvd-rk-prokommentirovali-informatsiyu.html
[wiki]: https://ru.wikipedia.org/wiki/Индивидуальный_идентификационный_номер
