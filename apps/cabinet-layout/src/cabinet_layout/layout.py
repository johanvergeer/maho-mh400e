"""Where every part goes. This is the file to edit when the layout changes."""

from collections.abc import Iterable, Mapping

from cabinet_layout.model import Box, Clearance, Item, Kind, Wall
from cabinet_layout.sizes import Size

CABINET = 830
CABINET_DEPTH = 420
DUCT = 40
RAIL = 35
# The servo drives are 194 deep and their connectors 70. They stick out in front of the back wall.
DRIVE_REACH = 264
HOLE = (510, 110)

RESERVE_TERMINALS = 8
TERMINALS = 21
STRIP_Y = 22

BREAKER = Clearance(below=40, above=40)
# Below a starter is its contactor, so only the breaker on top needs the full distance.
STARTER = Clearance(below=25, above=40)

SIGNAL_STRIPS = [
    ("X130", 1),
    ("X110", 2),
    ("X120", 1),
    ("X210", 2),
    ("X211 X", 6),
    ("X211 vert.", 6),
    ("X211 cross", 6),
    ("X220", 3),
    ("X230", 7),
    ("X231", 7),
    ("X232", 7),
]
LOW_VOLTAGE_MOTOR_STRIPS = [("X310", 2), ("X311", 2), ("X312", 2), ("X450", 1)]
POWER_STRIPS = [("X430", 2), ("X440", 1), ("X420", 3), ("X410", 6)]


def _item(tag: str, label: str, size: Size, clearance: Clearance | None = None) -> Item:
    mark = "*" if size.kind is Kind.ESTIMATE else ""
    return Item(Box(0, 0, size.width, size.height), size.kind, tag + mark, label, clearance or Clearance())


def _duct(x: float, y: float, width: float, height: float) -> Item:
    return Item(Box(x, y, width, height), Kind.DUCT)


def _free(x: float, y: float, width: float, height: float) -> Item:
    return Item(Box(x, y, width, height), Kind.RESERVE, "free", f"{width:.0f} x {height:.0f}")


def _place(item: Item, x: float, y: float) -> Item:
    box = Box(x, y, item.box.width, item.box.height)
    return Item(box, item.kind, item.tag, item.label, item.clearance)


def _row(wall: Wall, x: float, center: float, items: Iterable[Item], gap: float = 0) -> float:
    """Place items next to each other, centered on a height. Returns the right edge of the last one."""
    right = x
    for item in items:
        placed = _place(item, x, center - item.box.height / 2)
        wall.items.append(placed)
        right = placed.box.right
        x = right + gap
    return right


def _rail(wall: Wall, left: float, right: float, center: float) -> None:
    wall.rails.append(Box(left, center - RAIL / 2, right - left, RAIL))


def _strips(strips: list[tuple[str, int]], terminal: Size) -> list[Item]:
    """Terminal strips, each with 10 mm for an end clamp."""
    return [
        Item(Box(0, 0, round(count * terminal.width + 10, 1), terminal.height), terminal.kind, name, str(count))
        for name, count in strips
    ]


def _power_row(wall: Wall, sizes: Mapping[str, Size]) -> None:
    center = 639
    right = _row(
        wall,
        68,
        center,
        [
            _item("=F1-K1", "GV2ME16+LP4K", sizes["GV2ME16 + GV2AF01 + LP4K1210BW3 + GVAD0110"], STARTER),
            _item("=F3-K1", "GV2ME06+LP4K", sizes["GV2ME06 + GV2AF01 + LP4K0910BW3 + GVAD0110"], STARTER),
            _item("=F6-Q1", "GV2ME14", sizes["GV2ME14"], STARTER),
            _item("=F6-F1", "iC60N 4A", sizes["A9F74104"]),
            _item("=F26-F1", "iC60N 2A", sizes["A9F74102"]),
        ],
        gap=2,
    )
    _rail(wall, 60, right + 10, center)
    wall.items.append(_free(right + 16, 544, 410 - right - 16, 190))
    vfd = _item("=F1-J1", "VFD MS300", sizes["VFD9A0MS43AFSAA"], Clearance(30, 50, 30, 50))
    wall.items.append(_place(vfd, 449, 568))


def _contactor_row(wall: Wall, sizes: Mapping[str, Size]) -> None:
    center = 423
    right = _row(wall, 68, center, [_item(f"=F0-X{i}", "12X4", sizes["PTFIX 12X4"]) for i in range(1, 6)])
    contactors = [
        _item("=F1-K2", "LP1K0601", sizes["LP1K0601BD"]),
        _item("=F4-K1", "LP1K0601", sizes["LP1K0601BD"]),
        _item("=F6-K1", "LP4K0910", sizes["LP4K0910BW3"]),
    ]
    right = _row(wall, right + 10, center, contactors, gap=2)
    right = _row(wall, right + 10, center, [_item("=F6-X1/2", "110 V", _pair(sizes["PTFIX 6X1,5"]))])
    contactor = sizes["LP4K1210BW3"]
    reserve = Item(Box(0, 0, contactor.width, contactor.height), Kind.RESERVE, "reserve", "contactor")
    right = _row(wall, right + 24, center, [reserve] * 4, gap=2)
    _rail(wall, 60, right + 10, center)


def _pair(size: Size) -> Size:
    return Size(size.width * 2, size.height, size.kind)


def _control_row(wall: Wall, sizes: Mapping[str, Size]) -> None:
    center = 229
    terminal = sizes["EL1809"]
    box = Box(0, 0, terminal.width, terminal.height)
    supply = Clearance(left=10, right=10)
    right = _row(
        wall,
        68,
        center,
        [
            _item("=F16-N1", "EK1100", sizes["EK1100"]),
            *[Item(box, Kind.PART)] * TERMINALS,
            *[Item(box, Kind.RESERVE)] * RESERVE_TERMINALS,
            Item(Box(0, 0, sizes["EL9012"].width, sizes["EL9012"].height), Kind.PART),
        ],
    )
    _row(
        wall,
        right + 12,
        center,
        [
            _item("=F36-S1", "PSR", sizes["PSR-SCP-24DC/ESD/5X1/1X2/300"]),
            _item("=F36-X1/2", "6X1,5", _pair(sizes["PTFIX 6X1,5"])),
            _item("=F6-X3", "18X1,5", sizes["PTFIX 18X1,5 BU"]),
            _item("=F6-Q2", "CBM E8", sizes["CBM E8 24DC/0.5-10A NO-R"]),
            _item("=F6-G1", "TRIO-PS", sizes["TRIO-PS-2G/1AC/24DC/10"], supply),
            _item("=F6-G2", "TRIO-PS", sizes["TRIO-PS-2G/1AC/24DC/10"], supply),
        ],
        gap=10,
    )
    _rail(wall, 60, 773, center)


def _strip_row(wall: Wall, sizes: Mapping[str, Size]) -> None:
    """Signals on the left and power on the right, with protective earth in between."""
    terminal = next(size for reference, size in sizes.items() if reference.startswith("Terminal blocks"))
    center = STRIP_Y + terminal.height / 2
    right = _row(wall, 60, center, _strips(SIGNAL_STRIPS, terminal), gap=2)
    right = _row(wall, right + 8, center, _strips(LOW_VOLTAGE_MOTOR_STRIPS, terminal), gap=2)
    power = _strips(POWER_STRIPS, terminal)
    left = 775 - sum(item.box.width for item in power) - 2 * (len(power) - 1)
    earth = Box(right + 8, STRIP_Y, left - right - 16, terminal.height)
    wall.items.append(Item(earth, Kind.RESERVE, "PE"))
    _row(wall, left, center, power, gap=2)
    _rail(wall, 56, 779, center)


def back_wall(sizes: Mapping[str, Size]) -> Wall:
    """The back wall, with everything except the servo drives."""
    wall = Wall(
        "Back wall 830 x 830",
        Box(0, 0, CABINET, CABINET),
        blocked=Box(CABINET - DRIVE_REACH, 488, DRIVE_REACH, CABINET - 488),
    )
    wall.items += [
        _duct(15, 90, DUCT, 725),
        _duct(55, 775, 511, DUCT),
        _duct(55, 478, 720, DUCT),
        _duct(55, 328, 720, DUCT),
        _duct(55, 90, 720, DUCT),
        _duct(775, 90, DUCT, 428),
    ]
    _power_row(wall, sizes)
    _contactor_row(wall, sizes)
    _control_row(wall, sizes)
    _strip_row(wall, sizes)
    return wall


def side_wall(sizes: Mapping[str, Size]) -> Wall:
    """The right side wall, with the servo drives and what belongs to them."""
    wall = Wall("Right side wall 420 x 830 (back on the left, door on the right)", Box(0, 0, CABINET_DEPTH, CABINET))
    wall.items += [_duct(10, 448, 400, DUCT), _duct(10, 239, 400, DUCT)]
    # Clearance is 50 to a wall and 25 between two drives.
    wall.items += [
        _place(
            _item("=F7=F1-G1", "X 1 kW", sizes["ASD-B3A-1021-E"], Clearance(50, 80, 25, 100)),
            65,
            568,
        ),
        _place(
            _item("=F7=F2-G1", "vertical 1.5 kW", sizes["ASD-B3A-1521-E"], Clearance(25, 80, 25, 100)),
            170,
            568,
        ),
        _place(
            _item("=F7=F3-G1", "cross 1 kW", sizes["ASD-B3A-1021-E"], Clearance(25, 80, 50, 100)),
            275,
            568,
        ),
    ]
    center = 363.5
    _row(wall, 18, center, [_item(f"=F7=F{i}-Q1", "GV2ME16", sizes["GV2ME16"], BREAKER) for i in (1, 2, 3)], gap=8)
    contactors = [
        _item("=F7=F1-J1", "LP4K1210", sizes["LP4K1210BW3"]),
        _item("=F7=F2-K2", "LP4K1210", sizes["LP4K1210BW3"]),
        _item("=F7=F2-K1", "brake", sizes["LP1K0601BD"]),
        _item("=F7=F3-K1", "LP4K1210", sizes["LP4K1210BW3"]),
    ]
    _row(wall, 190, center, contactors, gap=8)
    _rail(wall, 12, 408, center)
    _row(wall, 20, 144, [_item(f"=F7=F{i}-F1", "filter", sizes["NF-10-1PH-DLC"]) for i in (1, 2, 3)], gap=12)
    wall.items.append(_free(230, 69, 170, 150))
    return wall
