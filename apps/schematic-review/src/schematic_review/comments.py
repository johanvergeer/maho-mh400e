"""Comments in a review copy: reading them, and placing, changing and answering them."""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

import pymupdf

AUTHOR = "Claude"
QUESTION = "Vraag:"
MARGIN = 3
MARKER = "review:"


class Color(StrEnum):
    """What a comment says about the drawing."""

    RED = "red"
    ORANGE = "orange"
    GREEN = "green"

    @property
    def rgb(self) -> tuple[float, float, float]:
        """Color of the rectangle."""
        return {Color.RED: (0.85, 0.0, 0.0), Color.ORANGE: (1.0, 0.5, 0.0), Color.GREEN: (0.0, 0.6, 0.2)}[self]


@dataclass(frozen=True)
class Reply:
    """An answer under a comment."""

    author: str
    text: str
    is_status: bool = False


@dataclass
class Comment:
    """A rectangle with a text. `key` is empty for a note that the maintainer placed."""

    key: str
    sheet: int
    rect: pymupdf.Rect
    color: Color | None
    author: str
    text: str
    replies: list[Reply] = field(default_factory=list)

    @property
    def question(self) -> str | None:
        """The question to the maintainer, when there is one."""
        _, found, question = self.text.partition(QUESTION)
        return question.strip() if found else None


def _key(annot: pymupdf.Annot) -> str:
    name = annot.info["id"]
    return name.removeprefix(MARKER) if name.startswith(MARKER) else ""


def _color(annot: pymupdf.Annot) -> Color | None:
    stroke = annot.colors["stroke"]
    if not stroke or len(stroke) != 3:  # ruff: ignore[magic-value-comparison] - red, green and blue
        return None
    return next((c for c in Color if all(abs(a - b) < 0.02 for a, b in zip(c.rgb, stroke, strict=True))), None)  # ruff: ignore[magic-value-comparison]


def _answer(doc: pymupdf.Document, annot: pymupdf.Annot, replies: list[Reply]) -> list[Reply]:
    """Add a reply, or a status from Acrobat, which replaces the earlier status of the same author."""
    author = annot.info["title"]
    model, state = (doc.xref_get_key(annot.xref, key)[1] for key in ("StateModel", "State"))
    if model == "null" and state == "null":
        return [*replies, Reply(author, annot.info["content"])]
    if model == "Marked":  # the private check mark in the comment list
        return replies
    kept = [r for r in replies if not (r.is_status and r.author == author)]
    return kept if state == "None" else [*kept, Reply(author, f"Status: {state}", is_status=True)]


def read_comments(doc: pymupdf.Document) -> list[Comment]:
    """Return every comment with its replies, in sheet order."""
    result = []
    for sheet, page in enumerate(doc.pages(), start=1):
        annots = list(page.annots())
        parents = {a.xref: a.irt_xref for a in annots}
        grouped = {a.xref for a in annots if doc.xref_get_key(a.xref, "RT")[1] == "/Group"}
        comments: dict[int, Comment] = {}
        for annot in annots:
            if not parents[annot.xref]:
                key, info = _key(annot), annot.info
                text = info["content"].removeprefix(f"{key}: ")
                comments[annot.xref] = Comment(key, sheet, annot.rect, _color(annot), info["title"], text)
        for annot in annots:
            top = annot.xref
            while parents.get(top):  # a reply can answer another reply
                top = parents[top]
            if top != annot.xref and top in comments and annot.xref not in grouped:
                comments[top].replies = _answer(doc, annot, comments[top].replies)
        result += comments.values()
    return result


def maintainer_texts(comments: list[Comment]) -> set[tuple[str, str]]:
    """Return what the maintainer wrote, with the comment it belongs to."""
    texts = {(c.key, r.text) for c in comments for r in c.replies if r.author != AUTHOR}
    return texts | {("NOTE", c.text) for c in comments if not c.key}


def _place(page: pymupdf.Page, place: dict[str, Any]) -> pymupdf.Rect:
    if "rect" in place:
        rect = pymupdf.Rect(place["rect"])
    else:
        found = page.search_for(place["find"])
        if len(found) != 1:
            where = "; ".join(str([round(v) for v in r]) for r in found) or "nowhere"
            raise ValueError(f"sheet {place['sheet']}: {place['find']!r} must occur once, found {where}")
        rect = found[0] + (-MARGIN, -MARGIN, MARGIN, MARGIN)
    if rect.is_empty or not page.rect.contains(rect):
        raise ValueError(f"sheet {place['sheet']}: {rect} is empty or outside the sheet")
    return rect


def _write(annot: pymupdf.Annot, text: str, subject: str, author: str = AUTHOR) -> None:
    annot.set_info(content=text, title=author, subject=subject)


def _recolor(annot: pymupdf.Annot, color: Color) -> None:
    annot.set_colors(stroke=color.rgb)
    annot.update()


def _find(doc: pymupdf.Document, key: str) -> list[tuple[pymupdf.Page, pymupdf.Annot]]:
    """Return the rectangles of a comment, the one with the text first."""
    found = [(page, a) for page in doc for a in page.annots() if _key(a) == key or _key(a).startswith(f"{key}/")]
    return sorted(found, key=lambda pair: _key(pair[1]))


def _add(doc: pymupdf.Document, item: dict[str, Any]) -> None:
    key, color, places = item["id"], Color(item["color"]), item["places"]
    for number, place in enumerate(places, start=1):
        page = doc[place["sheet"] - 1]
        annot = page.add_rect_annot(_place(page, place))
        annot.set_border(width=1.5)
        _recolor(annot, color)
        _write(annot, item["text"], key)
        name = f"{MARKER}{key}" if number == 1 else f"{MARKER}{key}/{number}"
        doc.xref_set_key(annot.xref, "NM", pymupdf.get_pdf_str(name))


def _edit(doc: pymupdf.Document, item: dict[str, Any]) -> None:
    found = _find(doc, item["id"])
    if "places" in item:
        raise ValueError(f"{item['id']} is already placed, leave out `places`")
    if "color" in item:
        for _, annot in found:
            _recolor(annot, Color(item["color"]))
    if "text" in item:
        _write(found[0][1], item["text"], item["id"])


def _reply(doc: pymupdf.Document, item: dict[str, Any]) -> None:
    found = _find(doc, item["id"])
    if not found:
        raise ValueError(f"there is no comment {item['id']} to answer")
    page, parent = found[0]
    parent_xref = parent.xref
    annot = page.add_text_annot(parent.rect.tl, item["text"])
    _write(annot, item["text"], item["id"], item.get("author", AUTHOR))
    doc.xref_set_key(annot.xref, "IRT", f"{parent_xref} 0 R")
    doc.xref_set_key(annot.xref, "RT", "/R")
    if "color" in item:
        for _, rectangle in _find(doc, item["id"]):
            _recolor(rectangle, Color(item["color"]))


def _label(doc: pymupdf.Document) -> None:
    """Start every comment with its number, and join its further rectangles to it.

    Acrobat shows a group as one comment. A group cannot cross sheets, so there the text is repeated.
    """
    for main in [c for c in read_comments(doc) if c.key and "/" not in c.key]:
        text = f"{main.key}: {main.text}"
        leaders: dict[int | None, int] = {}  # the first rectangle on each sheet
        for page, annot in _find(doc, main.key):
            if leaders and page.number not in leaders:
                text = f"{main.key}: {main.text} (Zelfde punt als op blad {main.sheet:02}.)"
            _write(annot, text, main.key)
            leader = leaders.setdefault(page.number, annot.xref)
            if leader != annot.xref:
                doc.xref_set_key(annot.xref, "IRT", f"{leader} 0 R")
                doc.xref_set_key(annot.xref, "RT", "/Group")


def apply(doc: pymupdf.Document, changes: dict[str, Any]) -> None:
    """Place, change and answer comments, as listed under `comment` and `reply`."""
    if unknown := changes.keys() - {"comment", "reply"}:
        raise ValueError(f"unknown: {', '.join(sorted(unknown))}")
    for item in changes.get("comment", []):
        (_edit if _find(doc, item["id"]) else _add)(doc, item)
    for item in changes.get("reply", []):
        _reply(doc, item)
    _label(doc)
