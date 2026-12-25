"""Makes the next review copy."""

from pathlib import Path
from typing import Any

import pymupdf

from schematic_review.comments import apply, read_comments
from schematic_review.overview import add_overview, sections
from schematic_review.versions import Review


def check_drawing(original: pymupdf.Document, copy: pymupdf.Document) -> None:
    """Check that the sheets below the comments look the same as in the original."""
    if len(copy) < len(original):
        raise ValueError("the review copy misses sheets of the original")
    for number in range(len(original)):
        ours, theirs = (d[number].get_pixmap(dpi=100, annots=False).samples for d in (copy, original))
        if ours != theirs:
            raise ValueError(f"sheet {number + 1} differs from the original")


def make_next(review: Review, changes: dict[str, Any]) -> Path:
    """Copy the latest version with its replies, apply the changes and add the overview."""
    if opened := review.opened():
        raise ValueError(f"save and close first: {', '.join(opened)}")
    latest = review.latest()
    target = review.next_path()
    with pymupdf.open(review.original) as original, pymupdf.open(latest or review.original) as doc:
        sheets = len(original)
        if len(doc) > sheets:
            doc.delete_pages(from_page=sheets, to_page=len(doc) - 1)
        before = read_comments(doc)
        apply(doc, changes)
        check_drawing(original, doc)
        source = [
            f"Origineel: {review.export}/{review.original.name}",
            f"Deze versie: {target.name}. Vorige versie: {latest.name if latest else 'geen'}.",
            "Klik op een regel om naar de plek op het schema te gaan.",
        ]
        add_overview(doc, sections(before, read_comments(doc)), source)
        content = doc.tobytes(garbage=3, deflate=True)
    review.folder.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as file:  # never overwrite a version
        file.write(content)
    return target
