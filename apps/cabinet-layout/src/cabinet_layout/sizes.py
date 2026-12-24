"""Sizes of the parts, read from the dimensions list."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

from cabinet_layout.model import Kind


@dataclass(frozen=True)
class Size:
    """Width and height of a part, and whether they are known or estimated."""

    width: float
    height: float
    kind: Kind = Kind.PART


def load_sizes(path: Path) -> dict[str, Size]:
    """Read the sizes by part reference. Parts without a height, such as wiring duct, are left out."""
    with path.open("rb") as file:
        parts = tomllib.load(file)["part"]
    return {
        part["reference"]: Size(
            part["width"], part["height"], Kind.ESTIMATE if part["status"] == "estimate" else Kind.PART
        )
        for part in parts
        if "height" in part
    }
