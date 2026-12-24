from pathlib import Path

from cabinet_layout.layout import back_wall, side_wall
from cabinet_layout.routing import Group, Network, load_groups, route
from cabinet_layout.sizes import load_sizes

CABINET = Path(__file__).parents[3] / "electrical/cabinet"


def _network() -> Network:
    sizes = load_sizes(CABINET / "dimensions.toml")
    return Network(back_wall(sizes), side_wall(sizes))


def test_every_listed_connection_has_a_way() -> None:
    groups = load_groups(CABINET / "connections.toml")

    used = route(_network(), groups)

    assert {name for counts in used.values() for name in counts} == {group.name for group in groups}


def test_a_wire_goes_through_the_duct_and_not_straight_to_the_next_part() -> None:
    network = _network()
    start, end = network.anchors["=F0-X1"], network.anchors["=F0-X2"]

    used = route(network, [Group("mains", "", [("=F0-X1", "=F0-X2")])])

    ways = sorted(used)
    assert (min(start, end), max(start, end)) not in ways
    assert len({y for stretch in ways for _, y in stretch}) == 2
