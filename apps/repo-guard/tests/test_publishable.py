import pytest

from repo_guard.publishable import find_problems


@pytest.mark.parametrize(
    ("line", "kind"),
    [
        ("Ask someone@supplier.nl", "e-mail address"),
        ("Call +31 6 12345678", "phone number"),
        ("Call 06-12345678", "mobile number"),
        ("Costs € 120", "price"),
        ("Costs 120 EUR", "price"),
        ("See /Users/someone/file.pdf", "home folder path"),
        (r"See C:\Users\someone\file.pdf", "home folder path"),
    ],
)
def test_refuses(line: str, kind: str) -> None:
    assert find_problems(f"fine\n{line}\n") == [(2, kind)]


@pytest.mark.parametrize(
    "line",
    [
        "git@github.com:someone/maho-mh400e.git",
        "Part 309773-03, order number 2903149",
        "EtherCAT terminal EL1008, 24 V DC, 0.5 A",
        "Wire =F7=F2+L1-G1.CN1:11 to =F6+L1-X3",
        "See manuals/delta/MS300.pdf, page 34",
        "Drawing 0612345678901",
    ],
)
def test_accepts(line: str) -> None:
    assert find_problems(line) == []


def test_accepts_own_address_only() -> None:
    assert find_problems("me@home.nl", ["Me@home.nl"]) == []
    assert find_problems("you@home.nl", ["me@home.nl"]) == [(1, "e-mail address")]
