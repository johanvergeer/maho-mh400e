"""Finds the way of every connection through the wiring ducts.

The side wall is folded open next to the back wall, so that one set of coordinates covers both.
"""

import heapq
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

from cabinet_layout.layout import HOLE
from cabinet_layout.model import Item, Kind, Wall

type Point = tuple[float, float]
type Stretch = tuple[Point, Point]

LEFT, RIGHT = 35, 795
TOP, UPPER, LOWER, BOTTOM = 795, 498, 348, 110
# Below the terminal strips there is no duct, but the cables to the machine go there.
FIELD = 11
SIDE = 830
SIDE_UPPER, SIDE_LOWER = 468, 259

POSITIONS: dict[str, Point] = {
    "supply": (LEFT, 650),
    "cable entry": (LEFT, FIELD),
    "transformer compartment": HOLE,
}


@dataclass(frozen=True)
class Group:
    """Connections with the same kind of voltage or signal."""

    name: str
    description: str
    connections: list[tuple[str, str]]


def load_groups(path: Path) -> list[Group]:
    """Read the connections per voltage."""
    with path.open("rb") as file:
        data = tomllib.load(file)
    return [
        Group(name, group["description"], [(start, end) for start, end in group["wires"] + group["cables"]])
        for name, group in data.items()
    ]


class Network:
    """The wiring ducts, with the points where a part connects to them."""

    def __init__(self, back: Wall, side: Wall) -> None:
        self._on_line: dict[tuple[str, float], set[Point]] = defaultdict(set)
        self._links: list[Stretch] = [((RIGHT, UPPER), (SIDE, SIDE_UPPER)), ((RIGHT, LOWER), (SIDE, SIDE_LOWER))]
        self.anchors: dict[str, Point] = dict(POSITIONS)
        for y, right in ((TOP, 546), (UPPER, RIGHT), (LOWER, RIGHT), (BOTTOM, RIGHT), (FIELD, RIGHT)):
            self._add("y", y, (LEFT, y), (right, y))
        self._add("x", LEFT, *[(LEFT, y) for y in (FIELD, BOTTOM, LOWER, UPPER, 650, TOP)])
        self._add("x", RIGHT, *[(RIGHT, y) for y in (BOTTOM, LOWER, UPPER)])
        for y in (SIDE_UPPER, SIDE_LOWER):
            self._add("y", y, (SIDE, y), (SIDE + 410, y))
        self._add("y", BOTTOM, HOLE)
        for item in back.items:
            self._connect(item, 0, (BOTTOM, LOWER, UPPER, TOP))
        for item in side.items:
            self._connect(item, SIDE, (SIDE_LOWER, SIDE_UPPER))
        terminals = [item.box for item in back.items if item.kind is Kind.PART and not item.tag]
        middle = (terminals[0].x + terminals[-1].right) / 2
        self._join("terminals", (middle, terminals[0].y + terminals[0].height / 2), (BOTTOM, LOWER))

    def _add(self, axis: str, position: float, *points: Point) -> None:
        self._on_line[axis, position].update(points)

    def _connect(self, item: Item, offset: float, ducts: tuple[float, ...]) -> None:
        if not item.tag or item.kind is Kind.RESERVE:
            return
        box = item.box
        x, y = offset + box.x + box.width / 2, box.y + box.height / 2
        below = [duct for duct in ducts if duct < y]
        above = [duct for duct in ducts if duct > y]
        if box.top < BOTTOM:
            below = [FIELD]
        near = (*below[-1:], *above[:1])
        self._join(item.tag.rstrip("*"), (x, y), near)

    def _join(self, name: str, point: Point, ducts: tuple[float, ...]) -> None:
        self.anchors[name] = point
        for duct in ducts:
            self._add("y", duct, (point[0], duct))
            self._links.append((point, (point[0], duct)))

    def stretches(self) -> list[Stretch]:
        """Every piece between two points where a connection can leave."""
        pieces = [piece for points in self._on_line.values() for piece in pairwise(sorted(points))]
        return pieces + self._links


def _length(stretch: Stretch) -> float:
    (x1, y1), (x2, y2) = stretch
    return abs(x1 - x2) + abs(y1 - y2)


def _shortest(neighbors: dict[Point, list[Point]], start: Point, end: Point, parts: set[Point]) -> list[Stretch]:
    queue: list[tuple[float, Point, tuple[Point, ...]]] = [(0, start, (start,))]
    seen = set()
    while queue:
        length, point, path = heapq.heappop(queue)
        if point == end:
            return [(min(pair), max(pair)) for pair in pairwise(path)]
        # A wire cannot pass through another part to get to the next duct.
        if point in seen or (point in parts and point != start):
            continue
        seen.add(point)
        for other in neighbors[point]:
            if other not in seen:
                heapq.heappush(queue, (length + _length((point, other)), other, (*path, other)))
    msg = f"no way from {start} to {end}"
    raise ValueError(msg)


def route(network: Network, groups: list[Group]) -> dict[Stretch, dict[str, int]]:
    """Count the connections of every group on each stretch of duct, along the shortest way."""
    neighbors: dict[Point, list[Point]] = defaultdict(list)
    for start, end in network.stretches():
        neighbors[start].append(end)
        neighbors[end].append(start)
    parts = {point for name, point in network.anchors.items() if name not in POSITIONS}
    used: dict[Stretch, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for group in groups:
        for start, end in group.connections:
            for stretch in _shortest(neighbors, network.anchors[start], network.anchors[end], parts):
                used[stretch][group.name] += 1
    return used
