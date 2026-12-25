import hashlib
from pathlib import Path

import pymupdf
import pytest
from typer.testing import CliRunner, Result

from schematic_review.cli import app
from schematic_review.comments import Comment, read_comments
from schematic_review.overview import Change, sections

FIRST = """
[[comment]]
id = "C1"
color = "orange"
text = "Eén contactor. Vraag: klopt dit?"
places = [{ sheet = 1, find = "-K3" }, { sheet = 2, rect = [10, 10, 50, 50] }]
[[comment]]
id = "C2"
color = "red"
text = "Fout"
places = [{ sheet = 2, find = "-K2" }]
"""


@pytest.fixture
def index(tmp_path: Path) -> Path:
    export = tmp_path / "exports" / "2025-01-01_1200"
    export.mkdir(parents=True)
    doc = pymupdf.open()
    for text in ("coil -K3", "contact -K2"):
        doc.new_page(width=842, height=595).insert_text((100, 100), text)
    link = {"kind": pymupdf.LINK_LAUNCH, "file": "datasheet.pdf", "to": pymupdf.Point(0, 0), "page": 0}
    doc.set_toc([[1, "Sheets", -1], [2, "Sheet 1", 1], [2, "Sheet 2", 2], [1, "Data sheet", -1, link]])
    original = export / "Schematic.pdf"
    doc.save(original)
    path = tmp_path / "index.toml"
    path.write_text(
        f'root = "{tmp_path}"\n[reviews.schematic]\npath = "reviews"\n'
        f'original = "exports/2025-01-01_1200/Schematic.pdf"\n'
        f'original_sha256 = "{hashlib.sha256(original.read_bytes()).hexdigest()}"\n',
        encoding="utf-8",
    )
    return path


def run(index: Path, changes: str) -> Result:
    return CliRunner().invoke(app, ["next", str(index), "-"], input=changes)


def copy_path(index: Path, number: int) -> Path:
    return index.parent / "reviews" / f"2025-01-01_1200_review-{number:02}.pdf"


def comments(index: Path, number: int) -> dict[str, Comment]:
    with pymupdf.open(copy_path(index, number)) as doc:
        return {c.key: c for c in read_comments(doc)}


def overview(index: Path, number: int) -> tuple[str, list[dict]]:
    with pymupdf.open(copy_path(index, number)) as doc:
        assert len(doc) == 3
        return doc[2].get_text(), doc[2].get_links()


def test_first_version_places_comments_and_lists_them(index: Path) -> None:
    result = run(index, FIRST)

    assert result.exit_code == 0, result.output
    found = comments(index, 1)
    assert found["C1"].color == "orange"
    assert found["C1/2"].text == "C1: Eén contactor. Vraag: klopt dit? (Zelfde punt als op blad 01.)"
    text, links = overview(index, 1)
    needed, info = text.split("Nog niet beantwoord")
    assert "klopt dit?" in needed
    assert "C2" in info
    assert "Schematic.pdf" in text
    assert [link["page"] for link in links] == [0, 1]


def test_next_version_keeps_replies_and_keeps_unanswered_comments(index: Path) -> None:
    run(index, FIRST)
    path = copy_path(index, 1)
    with pymupdf.open(path) as doc:
        parent = next(a for a in doc[0].annots())
        xref = parent.xref
        reply = doc[0].add_text_annot((10, 10), "Ja, klopt")
        reply.set_info(content="Ja, klopt", title="Johan")
        doc.xref_set_key(reply.xref, "IRT", f"{xref} 0 R")
        doc.saveIncr()

    result = run(index, '[[comment]]\nid = "C1"\ncolor = "green"\ntext = "Eén contactor."\n')

    assert result.exit_code == 0, result.output
    found = comments(index, 2)
    assert found["C1"].color == found["C1/2"].color == "green"
    assert [(r.author, r.text) for r in found["C1"].replies] == [("Johan", "Ja, klopt")]
    text, _ = overview(index, 2)
    unanswered, done = text.split("Afgehandeld")
    assert "C2, blad 02" in unanswered
    assert "C1, blad 01" in done
    assert "review-01.pdf" in text


def test_reply_goes_below_the_comment(index: Path) -> None:
    run(index, FIRST)

    result = run(index, '[[reply]]\nid = "C2"\ntext = "Toch goed"\ncolor = "green"\n')

    assert result.exit_code == 0, result.output
    comment = comments(index, 2)["C2"]
    assert (comment.text, comment.color, comment.replies[0].text) == ("Fout", "green", "Toch goed")
    assert "> Claude: Toch goed" in CliRunner().invoke(app, ["read", str(index)]).output


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ('[[reply]]\nid = "C9"\ntext = "x"\n', "no comment C9"),
        ('[[comment]]\nid="C9"\ncolor="red"\ntext="x"\nplaces=[{sheet=1, find="absent"}]\n', "nowhere"),
        ('[[comment]]\nid="C9"\ncolor="red"\ntext="x"\nplaces=[{sheet=1, rect=[0, 0, 9999, 5]}]\n', "outside"),
    ],
)
def test_wrong_changes_make_no_version(index: Path, changes: str, message: str) -> None:
    result = run(index, changes)

    assert result.exit_code == 1
    assert message in result.output
    assert not copy_path(index, 1).exists()


def test_refuses_a_changed_drawing(index: Path) -> None:
    run(index, FIRST)
    with pymupdf.open(copy_path(index, 1)) as doc:
        doc[1].insert_text((200, 200), "added")
        doc.saveIncr()

    result = run(index, "")

    assert result.exit_code == 1
    assert "sheet 2 differs" in result.output


def test_refuses_a_changed_original(index: Path) -> None:
    original = index.parent / "exports" / "2025-01-01_1200" / "Schematic.pdf"
    original.write_bytes(original.read_bytes() + b"\n")

    result = run(index, FIRST)

    assert result.exit_code == 1
    assert "differs from its sha256" in result.output


def test_bookmark_comes_first_and_leaves_the_others_alone(index: Path) -> None:
    for _ in range(3):
        assert run(index, "").exit_code == 0

    def others(path: Path) -> list[tuple]:
        with pymupdf.open(path) as doc:
            return [(*b[:3], b[3]["kind"], b[3].get("file")) for b in doc.get_toc(simple=False) if b[2] != 3]

    for number in (1, 2, 3):
        with pymupdf.open(copy_path(index, number)) as doc:
            assert doc.get_toc()[0] == [1, "Wat is er nieuw", 3]
            assert len(doc.get_toc()) == 5
        assert others(copy_path(index, number)) == others(index.parent / "exports/2025-01-01_1200/Schematic.pdf")


def test_overview_marks_what_is_new_and_what_changed(index: Path) -> None:
    run(index, FIRST)
    run(
        index,
        '[[comment]]\nid = "C2"\ntext = "Anders"\n'
        '[[comment]]\nid = "C3"\ncolor = "red"\ntext = "Erbij"\nplaces = [{ sheet = 1, find = "coil" }]\n',
    )

    with pymupdf.open(copy_path(index, 2)) as doc:
        after = read_comments(doc)
        assert doc[2].get_text().count("X\n") == 2
    with pymupdf.open(copy_path(index, 1)) as doc:
        before = read_comments(doc)
    changes = {e.comment.key: e.change for part in sections(before, after).values() for e in part}
    assert changes == {"C1": None, "C2": Change.CHANGED, "C3": Change.NEW}


def test_answered_comment_without_change_leaves_the_overview(index: Path) -> None:
    run(index, FIRST)
    run(index, '[[reply]]\nid = "C2"\nauthor = "Johan (chat)"\ntext = "Akkoord"\n')
    run(index, "")

    assert "C2, blad" in overview(index, 2)[0].split("Afgehandeld")[1]
    assert "C2, blad" not in overview(index, 3)[0]


def test_read_reports_an_answer_in_an_older_version(index: Path) -> None:
    run(index, FIRST)
    run(index, "")
    with pymupdf.open(copy_path(index, 1)) as doc:
        doc[0].add_text_annot((10, 10), "Losse notitie")
        doc.saveIncr()

    output = CliRunner().invoke(app, ["read", str(index)]).output

    assert "Only in 2025-01-01_1200_review-01.pdf: NOTE: Losse notitie" in output


def set_status(path: Path, state: str, model: str = "Review") -> None:
    """Set a status on C2 the way Acrobat does: a hidden note that answers the comment."""
    with pymupdf.open(path) as doc:
        parent = next(a for a in doc[1].annots() if a.info["id"] == "review:C2").xref
        note = doc[1].add_text_annot((10, 10), f"{state} set by johan")
        note.set_info(content=f"{state} set by johan", title="johan")
        doc.xref_set_key(note.xref, "IRT", f"{parent} 0 R")
        doc.xref_set_key(note.xref, "StateModel", f"({model})")
        doc.xref_set_key(note.xref, "State", f"({state})")
        doc.xref_set_key(note.xref, "F", "30")
        doc.saveIncr()


def test_status_counts_as_an_answer_and_survives_the_next_version(index: Path) -> None:
    run(index, FIRST)
    set_status(copy_path(index, 1), "Rejected")
    set_status(copy_path(index, 1), "Accepted")

    assert "> johan: Status: Accepted" in CliRunner().invoke(app, ["read", str(index)]).output
    assert run(index, "").exit_code == 0
    assert [r.text for r in comments(index, 2)["C2"].replies] == ["Status: Accepted"]
    assert comments(index, 2)["C2"].color == "red"
    assert "C2, blad" not in overview(index, 2)[0]


@pytest.mark.parametrize(("state", "model"), [("None", "Review"), ("Marked", "Marked")])
def test_cleared_status_and_check_mark_are_no_answer(index: Path, state: str, model: str) -> None:
    run(index, FIRST)
    set_status(copy_path(index, 1), state, model)

    assert comments(index, 1)["C2"].replies == []


def test_rectangles_on_one_sheet_are_one_comment(index: Path) -> None:
    run(index, FIRST.replace("sheet = 2, rect", "sheet = 1, rect"))
    run(index, '[[comment]]\nid = "C1"\ntext = "Anders"\n')

    assert comments(index, 2).keys() == {"C1", "C2"}
    assert comments(index, 2)["C1"].replies == []
    with pymupdf.open(copy_path(index, 2)) as doc:
        first, second = doc[0].annots()
        assert first.info["content"] == second.info["content"] == "C1: Anders"
        assert second.irt_xref == first.xref


def test_open_copy_blocks_the_next_version(index: Path) -> None:
    run(index, FIRST)
    with copy_path(index, 1).open("rb"):
        result = run(index, "")
        output = CliRunner().invoke(app, ["read", str(index)]).output

    assert result.exit_code == 1
    assert "save and close first: 2025-01-01_1200_review-01.pdf in " in result.output
    assert "Still open" in output
    assert run(index, "").exit_code == 0
