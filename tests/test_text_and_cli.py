import io
import json
import random

import pytest

from qujat import fake, find, mask
from qujat.__main__ import main

RNG = random.Random(11)
IIN, BIN, IBAN = fake.iin(RNG), fake.bin(RNG), fake.iban(RNG)
SPACED = " ".join(IBAN[i : i + 4] for i in range(0, 20, 4))
BROKEN = IIN[:-1] + str((int(IIN[-1]) + 1) % 10)


def test_find():
    text = f"ИИН{IIN}, БИН {BIN}; счёт {SPACED}, заказ {BROKEN}, {IIN}1"
    found = list(find(text))
    assert [(f.kind, f.value) for f in found] == [("iin", IIN), ("bin", BIN), ("iban", IBAN)]
    assert text[found[2].start : found[2].end] == SPACED


def test_mask():
    assert mask(f"от {IIN} на {IBAN}.") == "от [IIN] на [IBAN]."
    assert mask("ничего") == "ничего"


def test_check(capsys):
    assert main(["check", IIN, SPACED]) == 0
    assert capsys.readouterr().out.count("✓") == 2
    assert main(["check", IIN, BROKEN]) == 1
    assert "контрольный разряд" in capsys.readouterr().out


def test_check_json_and_kind(capsys):
    assert main(["check", "--json", "--kind", "iin", "--lang", "en", BIN]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["code"] == "is_bin"
    assert data["message"] == "this is a company BIN, not an IIN"


def test_check_stdin(capsys, monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO(f"{IIN}\n\n{BIN}\n"))
    assert main(["check", "-"]) == 0
    assert len(capsys.readouterr().out.splitlines()) == 2


def test_words_and_date(capsys):
    assert main(["words", "15"]) == 0
    assert capsys.readouterr().out == "Он бес теңге\nПятнадцать тенге\n"
    assert main(["date", "2026-12-21", "-l", "ru"]) == 0
    assert capsys.readouterr().out == "21 декабря 2026 года\n"
    assert main(["words", "много"]) == 2
    assert main(["date", "21.12.2026"]) == 2


def test_find_and_mask_files(tmp_path, capsys):
    path = tmp_path / "letter.txt"
    path.write_bytes(f"привет\nИИН {IIN}\n".encode())
    assert main(["find", str(path)]) == 0
    assert capsys.readouterr().out == f"2:5\tIIN\t{IIN}\n"
    assert main(["mask", str(path)]) == 0
    assert capsys.readouterr().out == "привет\nИИН [IIN]\n"
    assert main(["find", str(tmp_path / "missing")]) == 2


@pytest.mark.parametrize(("encoding", "delimiter"), [("utf-8-sig", ";"), ("kz1048", ";"), ("utf-8", ",")])
def test_csv(tmp_path, capsys, encoding, delimiter):
    zeros = next(n for n in iter(lambda: fake.iin(RNG), None) if n.startswith("0") and n[1] != "0")
    source, output = tmp_path / "in.csv", tmp_path / "out.csv"
    rows = [["Аты", "ИИН"], ["Әлия", IIN], ["Болат", zeros[1:]], ["Ғани", ""], ["Дана"]]
    source.write_bytes("\r\n".join(delimiter.join(row) for row in rows).encode(encoding))
    assert main(["csv", str(source), "-c", "иин", "-o", str(output)]) == 1
    lines = output.read_text("utf-8-sig").splitlines()
    assert lines[0].split(delimiter) == ["Аты", "ИИН", "qujat_ok", "qujat_problem", "qujat_hint"]
    assert lines[1].split(delimiter) == ["Әлия", IIN, "yes", "", ""]
    assert lines[2].endswith(delimiter + zeros)
    assert lines[4] == "Дана" + delimiter * 4
    assert "checked: 2, bad: 1" in capsys.readouterr().err


def test_csv_without_the_column(tmp_path, capsys):
    path = tmp_path / "in.csv"
    path.write_text("a,b\n1,2\n")
    assert main(["csv", str(path), "-c", "ИИН"]) == 2
    assert "a, b" in capsys.readouterr().err


def test_bank_and_fake(capsys):
    assert main(["bank", "601"]) == 0
    assert "HSBKKZKX" in capsys.readouterr().out
    assert main(["bank", "000"]) == 1
    assert main(["fake", "iban", "-n", "3", "--seed", "1"]) == 0
    first = capsys.readouterr().out
    main(["fake", "iban", "-n", "3", "--seed", "1"])
    assert capsys.readouterr().out == first
