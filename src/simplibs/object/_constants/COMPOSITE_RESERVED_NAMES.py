from simplibs.constant.shared_api import ATOM_RESERVED_NAMES


COMPOSITE_RESERVED_NAMES = ATOM_RESERVED_NAMES | frozenset({
    "_recalculate_self",
    "_recalculate_inners",
    "_inners",
    "_logic",
    "_decompose",
    "calculate_value",
    "decompose_value",
})
"""The reserved names of a composite: those of an atom and the members of the composite class."""


_DESIGN_NOTES = """
# COMPOSITE_RESERVED_NAMES — Names a Composite Keeps for Itself

## Purpose
`ATOM_RESERVED_NAMES` of the constant layer plus the methods, properties and hooks that only a
composite has. A mixin may not define them, and `make_composite_class` extends the set with the
names the inners create.

The attributes that the declarative classes carry are reserved as well: an inner named `Logic` or `Inners`
would make a slot of the same name, and that slot hides the attribute in the instance class. `_type` and
`_default` are already in the set of the atom, so a composite adds only `_inners`, `_logic` and `_decompose`.
"""
