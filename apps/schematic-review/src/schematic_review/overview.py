"""The last pages of a review copy: what is new, and what needs an answer."""

from dataclasses import dataclass
from enum import StrEnum

import pymupdf

from schematic_review.comments import AUTHOR, Color, Comment

LEFT, TOP, BOTTOM = 40, 45, 560
TEXT_LEFT = 262
WIDTH = 842
SIZE = 9
LINE = 12
LABELS = {Color.RED: "fout", Color.ORANGE: "uit te werken", Color.GREEN: "gecontroleerd"}
BLUE = (0.0, 0.2, 0.7)
TITLE = "Wat is er nieuw"


class Change(StrEnum):
    """How a comment differs from the previous version. The value is its column."""

    NEW = "Nieuw"
    CHANGED = "Aangepast"


COLUMNS = {Change.NEW: 172, Change.CHANGED: 208}


@dataclass(frozen=True)
class Entry:
    """One line of the overview."""

    comment: Comment
    text: str
    change: Change | None


def _content(comment: Comment) -> tuple[object, ...]:
    return comment.color, comment.text, tuple(comment.replies)


def _answered(comment: Comment) -> bool:
    """Whether the maintainer had the last word, or the point was checked and right."""
    if comment.replies:
        return comment.replies[-1].author != AUTHOR
    return comment.color == Color.GREEN


def sections(before: list[Comment], after: list[Comment]) -> dict[str, list[Entry]]:
    """List every comment without an answer, and the answered ones that changed."""
    old = {c.key: _content(c) for c in before}
    questions, unanswered, answered = [], [], []
    for comment in after:
        if not comment.key or "/" in comment.key:  # a note of the maintainer, or a second rectangle
            continue
        change = None
        if comment.key not in old:
            change = Change.NEW
        elif old[comment.key] != _content(comment):
            change = Change.CHANGED
        text = next((r.text for r in reversed(comment.replies) if not r.is_status), comment.text)
        if _answered(comment):
            if change:
                answered.append(Entry(comment, text, change))
        elif comment.question:
            questions.append(Entry(comment, comment.question, change))
        else:
            unanswered.append(Entry(comment, text, change))
    parts = {"Antwoord nodig": questions, "Nog niet beantwoord": unanswered}
    return parts | ({"Afgehandeld": answered} if answered else {})


def _wrap(text: str, width: float) -> list[str]:
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and pymupdf.get_text_length(longer, fontsize=SIZE) > width:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def _draw(page: pymupdf.Page, y: float, entry: Entry, lines: list[str]) -> float:
    """Draw one linked line of the overview, and return where the next one goes."""
    comment, top = entry.comment, y + 3
    page.insert_text((LEFT, y + LINE), f"{comment.key}, blad {comment.sheet:02}", fontsize=SIZE, color=BLUE)
    if comment.color:
        label = LABELS[comment.color]
        page.insert_text((LEFT + 65, y + LINE), label, fontsize=SIZE, color=comment.color.rgb)
    if entry.change:
        page.insert_text((COLUMNS[entry.change] + 10, y + LINE), "X", fontsize=SIZE, fontname="hebo")
    for line in lines:
        y += LINE
        page.insert_text((TEXT_LEFT, y), line, fontsize=SIZE)
    y += 5
    page.insert_link(
        {
            "kind": pymupdf.LINK_GOTO,
            "from": pymupdf.Rect(LEFT, top, WIDTH - LEFT, y),
            "page": comment.sheet - 1,
            "to": pymupdf.Point(max(comment.rect.x0 - 150, 0), max(comment.rect.y0 - 100, 0)),
            "zoom": 2,
        }
    )
    return y


def _xref(doc: pymupdf.Document, xref: int, key: str) -> int | None:
    """Return the object that a key refers to."""
    kind, value = doc.xref_get_key(xref, key)
    return int(value.split()[0]) if kind == "xref" else None


def _bookmark(doc: pymupdf.Document, page: int) -> None:
    """Put a bookmark to the overview first, or point the existing one to it.

    `Document.set_toc` would rewrite the bookmarks of the schematic too, and it fails on its links to files.
    """
    catalog = doc.pdf_catalog()
    root = _xref(doc, catalog, "Outlines")
    if root is None:
        root = doc.get_new_xref()
        doc.update_object(root, "<</Type/Outlines>>")
        doc.xref_set_key(catalog, "Outlines", f"{root} 0 R")
    item = first = _xref(doc, root, "First")
    if item is None or doc.xref_get_key(item, "Title")[1] != TITLE:
        item = doc.get_new_xref()
        doc.update_object(item, f"<</Title {pymupdf.get_pdf_str(TITLE)}/Parent {root} 0 R>>")
        if first is None:
            doc.xref_set_key(root, "Last", f"{item} 0 R")
        else:
            doc.xref_set_key(item, "Next", f"{first} 0 R")
            doc.xref_set_key(first, "Prev", f"{item} 0 R")
        doc.xref_set_key(root, "First", f"{item} 0 R")
    doc.xref_set_key(item, "A", "null")
    doc.xref_set_key(item, "Dest", f"[{doc.page_xref(page)} 0 R /Fit]")


def add_overview(doc: pymupdf.Document, parts: dict[str, list[Entry]], source: list[str]) -> None:
    """Add the overview after the last sheet, with a bookmark, and let the PDF open there."""
    first = len(doc)
    page = doc.new_page(width=WIDTH, height=595)
    y = TOP
    page.insert_text((LEFT, y), TITLE, fontsize=16, fontname="hebo")
    for line in source:
        y += LINE + 2
        page.insert_text((LEFT, y), line, fontsize=SIZE)
    for title, entries in parts.items():
        blocks = [(e, _wrap(e.text, WIDTH - TEXT_LEFT - LEFT)) for e in entries]
        y += 30
        if y + 40 > BOTTOM:
            page, y = doc.new_page(width=WIDTH, height=595), TOP
        page.insert_text((LEFT, y), title, fontsize=12, fontname="hebo")
        for change, x in COLUMNS.items():
            page.insert_text((x, y), change, fontsize=SIZE, fontname="hebo")
        y += 6
        if not blocks:
            y += LINE
            page.insert_text((LEFT, y), "Niets.", fontsize=SIZE)
        for entry, lines in blocks:
            if y + LINE * len(lines) + 5 > BOTTOM:
                page, y = doc.new_page(width=WIDTH, height=595), TOP
            y = _draw(page, y, entry, lines)
    doc.xref_set_key(doc.pdf_catalog(), "OpenAction", f"[{doc.page_xref(first)} 0 R /Fit]")
    _bookmark(doc, first)
    doc.xref_set_key(doc.pdf_catalog(), "PageMode", "/UseOutlines")
