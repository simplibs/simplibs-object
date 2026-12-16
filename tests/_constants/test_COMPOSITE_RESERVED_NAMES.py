from simplibs.constant.shared_api import ATOM_RESERVED_NAMES
from simplibs.object._constants import COMPOSITE_RESERVED_NAMES

# The names that only a composite adds to the reserved names of an atom.
COMPOSITE_ONLY = {
    "_recalculate_self",
    "_recalculate_inners",
    "_inners",
    "_logic",
    "_decompose",
    "calculate_value",
    "decompose_value",
}


def test_it_is_an_immutable_set() -> None:
    assert type(COMPOSITE_RESERVED_NAMES) is frozenset


def test_it_adds_exactly_the_names_of_a_composite_to_the_names_of_an_atom() -> None:
    assert COMPOSITE_RESERVED_NAMES - ATOM_RESERVED_NAMES == COMPOSITE_ONLY


def test_it_keeps_every_name_of_an_atom() -> None:
    assert ATOM_RESERVED_NAMES <= COMPOSITE_RESERVED_NAMES


def test_the_added_names_are_new_to_the_atom() -> None:
    assert not COMPOSITE_ONLY & ATOM_RESERVED_NAMES


def test_the_attributes_of_the_declaration_are_reserved_by_the_atom_and_by_the_composite() -> None:
    assert {"_type", "_default", "_validate"} <= ATOM_RESERVED_NAMES
    assert {"_type", "_default", "_validate", "_inners", "_logic", "_decompose"} <= COMPOSITE_RESERVED_NAMES
