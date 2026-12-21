"""Command line: ``qujat check|words|date|find|mask|csv|bank|fake``."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import sys
from pathlib import Path

from . import (
    BANKS_AS_OF,
    BIN,
    IBAN,
    IIN,
    Check,
    __version__,
    bank,
    check,
    date_in_words,
    fake,
    find,
    mask,
    tenge_in_words,
)
from ._table import check_csv, decode


def _facts(document: IIN | BIN | IBAN | None) -> dict[str, object]:
    if isinstance(document, IIN):
        born = document.birth_date
        return {"born": born.isoformat() if born else None, "sex": document.sex, "foreign": document.foreign}
    if isinstance(document, BIN):
        registered = f"{document.year}-{document.month:02d}"
        return {"registered": registered, "entity": document.entity, "unit": document.unit}
    if isinstance(document, IBAN):
        return {"bank_code": document.bank_code, "bank": document.bank.name if document.bank else None}
    return {}


def _as_json(result: Check, lang: str) -> dict[str, object]:
    data: dict[str, object] = {"input": result.text, "kind": result.kind, "ok": result.ok}
    if result.error:
        message = result.error.message(lang)  # type: ignore[arg-type]
        return {**data, "code": result.error.code, "message": message, "hint": result.error.hint}
    return {**data, "value": str(result.document), **_facts(result.document)}


def _check(args: argparse.Namespace) -> int:
    values = args.values
    if values == ["-"]:
        values = [line.strip() for line in sys.stdin if line.strip()]
    results = [check(value, args.kind) for value in values]
    for result in results:
        if args.json:
            print(json.dumps(_as_json(result, args.lang), ensure_ascii=False))
        elif result.error:
            print(f"✗ {result.kind.upper():4} {result.text}  {result.error.message(args.lang)}")
        else:
            facts = ", ".join(f"{k}: {v}" for k, v in _facts(result.document).items() if v)
            print(f"✓ {result.kind.upper():4} {result.document}  {facts}".rstrip())
    return 0 if all(result.ok for result in results) else 1


def _words(args: argparse.Namespace) -> int:
    for lang in ("kk", "ru") if args.lang == "both" else (args.lang,):
        print(tenge_in_words(args.amount, lang, figures=args.figures, always_tiyn=args.always_tiyn))
    return 0


def _date(args: argparse.Namespace) -> int:
    day = dt.date.fromisoformat(args.day) if args.day else dt.date.today()
    for lang in ("kk", "ru") if args.lang == "both" else (args.lang,):
        print(date_in_words(day, lang))
    return 0


def _read(name: str) -> str:
    return decode(sys.stdin.buffer.read() if name == "-" else Path(name).read_bytes())


def _find(args: argparse.Namespace) -> int:
    number = 0
    for line_number, line in enumerate(_read(args.file).splitlines(), 1):
        for found in find(line):
            number += 1
            print(f"{line_number}:{found.start + 1}\t{found.kind.upper()}\t{found.value}")
    return 0 if number else 1


def _mask(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(newline="")  # keep the line endings of the source, also on Windows
    sys.stdout.write(mask(_read(args.file)))
    return 0


def _csv(args: argparse.Namespace) -> int:
    table, checked, bad = check_csv(Path(args.file), args.column, args.kind, args.lang)
    if args.output:
        # The byte order mark tells Excel that the file is UTF-8.
        Path(args.output).write_bytes(table.encode("utf-8-sig"))
    else:
        sys.stdout.write(table.replace("\r\n", "\n"))
    print(f"checked: {checked}, bad: {bad}", file=sys.stderr)
    return 1 if bad else 0


def _bank(args: argparse.Namespace) -> int:
    found = bank(args.code)
    if not found:
        print(f"{args.code}: not in the National Bank directory of {BANKS_AS_OF}", file=sys.stderr)
        return 1
    print(f"{found.code}  {found.bic}  {found.name}")
    return 0


def _fake(args: argparse.Namespace) -> int:
    rng = random.Random(args.seed)
    make = {"iin": fake.iin, "bin": fake.bin, "iban": fake.iban}[args.kind]
    for _ in range(args.n):
        print(make(rng))
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="qujat", description="Kazakhstan IIN, BIN, IBAN, amounts and dates in words")
    parser.add_argument("--version", action="version", version=f"qujat {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    kinds = ("iin", "bin", "iban")

    p = commands.add_parser("check", help="check numbers and explain what is wrong")
    p.add_argument("values", nargs="+", metavar="VALUE", help='numbers, or "-" to read them from stdin line by line')
    p.add_argument("-k", "--kind", choices=kinds, help="what the numbers must be (default: detect)")
    p.add_argument("-l", "--lang", choices=("ru", "kk", "en"), default="ru", help="language of the messages")
    p.add_argument("--json", action="store_true", help="one JSON object per line")
    p.set_defaults(run=_check)

    p = commands.add_parser("words", help="spell an amount in tenge")
    p.add_argument("amount")
    p.add_argument("-l", "--lang", choices=("ru", "kk", "both"), default="both")
    p.add_argument("-f", "--figures", action="store_true", help="figures first, words in brackets")
    p.add_argument("--always-tiyn", action="store_true", help='write "00 тиын" as well')
    p.set_defaults(run=_words)

    p = commands.add_parser("date", help="write a date for a legal document")
    p.add_argument("day", nargs="?", metavar="YYYY-MM-DD", help="default: today")
    p.add_argument("-l", "--lang", choices=("ru", "kk", "both"), default="both")
    p.set_defaults(run=_date)

    p = commands.add_parser("find", help="list the numbers found in a text file")
    p.add_argument("file", help='path, or "-" for stdin')
    p.set_defaults(run=_find)

    p = commands.add_parser("mask", help="print a text with the numbers replaced by [IIN], [BIN] and [IBAN]")
    p.add_argument("file", help='path, or "-" for stdin')
    p.set_defaults(run=_mask)

    p = commands.add_parser("csv", help="check a column of a CSV file")
    p.add_argument("file")
    p.add_argument("-c", "--column", required=True, help="column name")
    p.add_argument("-k", "--kind", choices=kinds, help="what the column must contain (default: detect)")
    p.add_argument("-o", "--output", help="write the result here instead of stdout")
    p.add_argument("-l", "--lang", choices=("ru", "kk", "en"), default="ru", help="language of the messages")
    p.set_defaults(run=_csv)

    p = commands.add_parser("bank", help="find a bank by its code from an IBAN or by BIC")
    p.add_argument("code")
    p.set_defaults(run=_bank)

    p = commands.add_parser("fake", help="make up numbers for tests that belong to nobody")
    p.add_argument("kind", choices=kinds)
    p.add_argument("-n", type=int, default=1)
    p.add_argument("--seed", type=int)
    p.set_defaults(run=_fake)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # Windows consoles often default to a code page without Kazakh letters
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = _parser().parse_args(argv)
    try:
        code: int = args.run(args)
    except (ValueError, OSError) as error:
        print(f"qujat: {error}", file=sys.stderr)
        return 2
    return code


if __name__ == "__main__":
    sys.exit(main())
