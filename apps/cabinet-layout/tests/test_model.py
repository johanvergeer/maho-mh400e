from cabinet_layout.model import Box, Clearance, Item, Kind, Wall, find_problems


def _wall(*items: Item, blocked: Box | None = None) -> Wall:
    return Wall("wall", Box(0, 0, 100, 100), list(items), blocked=blocked)


def test_items_that_only_touch_are_fine() -> None:
    assert find_problems(_wall(Item(Box(0, 0, 10, 10), Kind.PART, "a"), Item(Box(10, 0, 10, 10), Kind.PART, "b"))) == []


def test_clearance_is_kept_free() -> None:
    a = Item(Box(0, 0, 10, 10), Kind.PART, "a", clearance=Clearance(right=5))

    assert find_problems(_wall(a, Item(Box(14, 0, 10, 10), Kind.PART, "b"))) == ["wall: a is too close to b"]


def test_clearance_must_fit_on_the_wall() -> None:
    a = Item(Box(0, 85, 10, 10), Kind.PART, "a", clearance=Clearance(above=10))

    assert find_problems(_wall(a)) == ["wall: a does not fit on the wall"]


def test_only_duct_may_be_out_of_reach() -> None:
    blocked = Box(50, 50, 50, 50)
    part = Item(Box(45, 45, 10, 10), Kind.PART, "a")
    duct = Item(Box(60, 60, 10, 10), Kind.DUCT)

    assert find_problems(_wall(part, duct, blocked=blocked)) == ["wall: a cannot be reached"]
