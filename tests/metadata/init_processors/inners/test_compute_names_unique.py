from simplibs.object import create_simple_object
from simplibs.object.metadata.init_processors.inners import compute_names_unique


def test_the_names_of_a_tree_that_does_not_repeat_are_unique(area_class, depth_class) -> None:
    assert compute_names_unique("volume", (area_class, depth_class)) == (
        True,
        {"volume", "area", "width", "height", "depth"},
    )


def test_one_atom_gives_its_name_and_the_name_of_the_composite(width_class) -> None:
    assert compute_names_unique("area", (width_class,)) == (True, {"area", "width"})


def test_the_same_inner_twice_repeats_a_name(width_class) -> None:
    assert compute_names_unique("area", (width_class, width_class)) == (False, {"area", "width"})


def test_an_inner_named_like_the_composite_repeats_a_name(width_class) -> None:
    assert compute_names_unique("width", (width_class,)) == (False, {"width"})


def test_two_inners_that_share_a_deeper_name_repeat_it(area_class, width_class, depth_class) -> None:
    wide = create_simple_object(
        "Wide",
        inners=(width_class, depth_class),
        value_type=int,
        logic=lambda width, depth: width * depth,
    )

    unique, names = compute_names_unique("outer", (area_class, wide))

    assert unique is False
    assert names == {"outer", "area", "width", "height", "wide", "depth"}


def test_an_inner_composite_with_repeated_names_makes_the_whole_not_unique(area_class, width_class, depth_class) -> None:
    wide = create_simple_object(
        "Wide",
        inners=(width_class, depth_class),
        value_type=int,
        logic=lambda width, depth: width * depth,
    )
    outer = create_simple_object("Outer", inners=(area_class, wide), value_type=int, logic=lambda area, wide: area * wide)
    extra = create_simple_object("Extra", default=1, value_type=int)

    unique, names = compute_names_unique("top", (outer, extra))

    assert outer.meta.names_unique is False
    assert unique is False
    assert "extra" in names


def test_no_inners_give_only_the_name_of_the_composite() -> None:
    assert compute_names_unique("area", ()) == (True, {"area"})
