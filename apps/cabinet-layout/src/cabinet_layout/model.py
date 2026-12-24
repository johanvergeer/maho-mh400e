"""Rectangles on the walls of the cabinet. All sizes are in mm."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Self


class Kind(Enum):
    """What a rectangle stands for."""

    PART = "part"
    DUCT = "wiring duct"
    RESERVE = "reserve / free"
    ESTIMATE = "size estimated"


@dataclass(frozen=True)
class Clearance:
    """Space that must stay free around a part."""

    left: float = 0
    below: float = 0
    right: float = 0
    above: float = 0


@dataclass(frozen=True)
class Box:
    """A rectangle with its origin at the bottom left."""

    x: float
    y: float
    width: float
    height: float

    @property
    def right(self) -> float:
        """The right edge."""
        return self.x + self.width

    @property
    def top(self) -> float:
        """The top edge."""
        return self.y + self.height

    def grow(self, by: Clearance) -> Self:
        """The box with the clearance around it."""
        return type(self)(
            self.x - by.left,
            self.y - by.below,
            self.width + by.left + by.right,
            self.height + by.below + by.above,
        )

    def overlaps(self, other: Self, tolerance: float = 0.01) -> bool:
        """Whether two boxes share more than an edge."""
        return (
            self.x < other.right - tolerance
            and other.x < self.right - tolerance
            and self.y < other.top - tolerance
            and other.y < self.top - tolerance
        )

    def fits_in(self, other: Self, tolerance: float = 0.01) -> bool:
        """Whether this box lies completely inside the other one."""
        return (
            self.x >= other.x - tolerance
            and self.y >= other.y - tolerance
            and self.right <= other.right + tolerance
            and self.top <= other.top + tolerance
        )


@dataclass(frozen=True)
class Item:
    """Something that takes up space on a wall."""

    box: Box
    kind: Kind
    tag: str = ""
    label: str = ""
    clearance: Clearance = field(default_factory=Clearance)

    @property
    def name(self) -> str:
        """How to refer to the item in a message."""
        return self.tag or self.kind.value


@dataclass
class Wall:
    """One wall, seen from inside the cabinet."""

    title: str
    box: Box
    items: list[Item] = field(default_factory=list)
    rails: list[Box] = field(default_factory=list)
    blocked: Box | None = None
    """Area that cannot be reached. Only wiring duct may go there."""


def find_problems(wall: Wall) -> list[str]:
    """Items that overlap, do not fit, lack clearance or cannot be reached."""
    problems = []
    for item in wall.items:
        needed = item.box.grow(item.clearance)
        if not needed.fits_in(wall.box):
            problems.append(f"{wall.title}: {item.name} does not fit on the wall")
        if wall.blocked and item.kind is not Kind.DUCT and item.box.overlaps(wall.blocked):
            problems.append(f"{wall.title}: {item.name} cannot be reached")
        problems.extend(
            f"{wall.title}: {item.name} is too close to {other.name}"
            for other in wall.items
            if other is not item and needed.overlaps(other.box)
        )
    return problems
