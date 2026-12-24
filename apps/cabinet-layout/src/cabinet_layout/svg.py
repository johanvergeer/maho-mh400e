"""Draws the walls as SVG."""

from html import escape

from cabinet_layout.layout import HOLE, RESERVE_TERMINALS, STRIP_Y, TERMINALS
from cabinet_layout.model import Box, Clearance, Item, Kind, Wall

MARGIN = 70
GAP = 110
FOOTER = 130
WIDE = 75
NARROW = 25
SMALL = 44
LOW = 80

COLORS = {Kind.PART: "#cfe3f7", Kind.DUCT: "#d0d0d0", Kind.RESERVE: "#d5f0d0", Kind.ESTIMATE: "#fbe9b8"}


def _text(x: float, y: float, text: str, size: int = 12, *, anchor: str = "middle", turned: bool = False) -> str:
    turn = f' transform="rotate(-90 {x:.1f} {y:.1f})"' if turned else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"{turn}>{escape(text)}</text>'


class _Canvas:
    """Turns wall coordinates, with the origin at the bottom left, into SVG coordinates."""

    def __init__(self, wall: Wall, left: float) -> None:
        self.wall = wall
        self.left = left
        self.bottom = MARGIN + wall.box.height
        self.lines: list[str] = []

    def rect(self, box: Box, fill: str, stroke: str = "#333", *, dash: str = "none", width: int = 1) -> None:
        self.lines.append(
            f'<rect x="{self.left + box.x:.1f}" y="{self.bottom - box.top:.1f}" width="{box.width:.1f}" '
            f'height="{box.height:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" '
            f'stroke-dasharray="{dash}"/>'
        )

    def text(self, x: float, y: float, text: str, size: int = 12, *, anchor: str = "middle") -> None:
        self.lines.append(_text(self.left + x, self.bottom - y, text, size, anchor=anchor))

    def _label(self, item: Item) -> None:
        box = item.box
        x = self.left + box.x + box.width / 2
        y = self.bottom - box.y - box.height / 2
        if box.width >= WIDE:
            lines = [_text(x, y - 2, item.tag), _text(x, y + 13, item.label, 11)]
        elif box.y == STRIP_Y:
            text = f"{item.tag} ({item.label})" if item.label else item.tag
            lines = [_text(x + 3, y, text, 9, turned=True)]
        elif box.width < SMALL and box.height < LOW:
            lines = [_text(x - 2, y, item.tag, 8, turned=True), _text(x + 8, y, item.label, 7, turned=True)]
        elif box.width <= NARROW:
            lines = [_text(x + 4, y, f"{item.tag} {item.label}", 11, turned=True)]
        elif box.height >= LOW:
            lines = [_text(x - 3, y, item.tag, 11, turned=True), _text(x + 11, y, item.label, 10, turned=True)]
        else:
            lines = [_text(x, y - 2, item.tag.removeprefix("=F7"), 9), _text(x, y + 10, item.label, 8)]
        self.lines += lines

    def draw(self) -> None:
        wall = self.wall
        self.rect(wall.box, "#f4f4f4", "#000", width=2)
        self.text(wall.box.width / 2, wall.box.height + 20, wall.title, 13)
        if wall.blocked:
            self.rect(wall.blocked, "#f6d5d5", "#c33", dash="6 4")
            x = wall.blocked.x + wall.blocked.width / 2
            self.text(x, 690, "behind the servo drives", 14)
            self.text(x, 670, f"{wall.blocked.width:.0f} mm deep: no access", 14)
        for rail in wall.rails:
            self.rect(rail, "#e6e6e6", "#999")
        for item in wall.items:
            if item.clearance != Clearance():
                self.rect(item.box.grow(item.clearance), "none", "#69c", dash="3 3")
        for item in wall.items:
            self.rect(item.box, COLORS[item.kind])
            if item.tag:
                self._label(item)


def _back_wall_notes(canvas: _Canvas) -> None:
    canvas.text(238, 225, f"{TERMINALS} Beckhoff terminals =F..-N1-N..", 13)
    canvas.text(412, 225, f"{RESERVE_TERMINALS} reserve")
    canvas.text(260, 8, "24 V signals")
    canvas.text(511, 8, "24 V motors", 11)
    canvas.text(706, 8, "110 to 400 V, motors")
    x, y = HOLE
    canvas.lines.append(
        f'<circle cx="{canvas.left + x}" cy="{canvas.bottom - y}" r="17.5" fill="#fff" stroke="#c33" stroke-width="2"/>'
    )
    canvas.text(x + 25, y - 4, "hole 35 to transformer compartment", 11, anchor="start")


def _legend(y: float) -> list[str]:
    lines = []
    for number, (kind, color) in enumerate(COLORS.items()):
        x = MARGIN + number * 190
        lines += [
            f'<rect x="{x}" y="{y - 14}" width="18" height="18" fill="{color}" stroke="#333"/>',
            _text(x + 26, y, kind.value, 14, anchor="start"),
        ]
    door = "selectors =F7=F1-S2, =F7=F2-S2, =F7=F3-S2 (inside) and heat exchanger =F26-M1 (outside)"
    return [
        *lines,
        _text(MARGIN, y + 30, f"On the door: {door}. Not drawn.", 14, anchor="start"),
        _text(
            MARGIN,
            y + 52,
            "Dashed blue: clearance. * size is an estimate. Dimensions in mm. Draft, not for drilling.",
            14,
            anchor="start",
        ),
    ]


def render(back: Wall, side: Wall) -> str:
    """Draw both walls next to each other, with a legend below."""
    left = _Canvas(back, MARGIN)
    right = _Canvas(side, MARGIN + back.box.width + GAP)
    left.draw()
    _back_wall_notes(left)
    right.draw()
    width = 2 * MARGIN + back.box.width + GAP + side.box.width
    height = MARGIN + back.box.height + FOOTER
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        'font-family="Helvetica,Arial" fill="#111">',
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
        *left.lines,
        *right.lines,
        *_legend(MARGIN + back.box.height + 35),
        "</svg>",
    ]
    return "\n".join(lines) + "\n"
