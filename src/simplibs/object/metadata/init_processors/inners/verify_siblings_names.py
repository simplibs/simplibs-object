from typing import TYPE_CHECKING
# Outers
from ...._constants import INNER_FORBIDDEN_NAMES
# Inners
from ._validations import validate_inner_name_not_claimed, validate_inner_name_not_reserved
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def verify_siblings_names(
    raw_inners: tuple["SimpleClassLike", ...],
    owner_class: "SimpleClassLike",
) -> None:
    """Check that the direct inners create no reserved attribute and no attribute twice.

    Args:
        raw_inners: The `_inners` tuple.
        owner_class: The declarative class that is being defined.
    """

    # 1. The names claimed so far
    claimed: dict[str, "SimpleClassLike"] = {}

    # 2. Every inner
    for inner in raw_inners:
        inner_meta = inner.meta

        # 2.1 Each of the three attributes it creates
        for attr_name in (
            inner_meta.name_snake,
            f"{inner_meta.name_snake}_instance",
            inner_meta.name_private,
        ):
            # 2.2 Fast path: a name that is free; the checks run only when it is not
            if attr_name in INNER_FORBIDDEN_NAMES or attr_name in claimed:
                validate_inner_name_not_reserved(attr_name, inner, owner_class)
                validate_inner_name_not_claimed(attr_name, inner, claimed, owner_class)

            # 2.3 Remember the owner
            claimed[attr_name] = inner


_DESIGN_NOTES = """
# verify_siblings_names — Names of the Direct Inners

## Purpose
Each inner creates three attributes on the composite instance: `name_snake` (the value),
`name_snake_instance` (the instance of the inner) and `name_private` (the slot). None of them may be
reserved (`INNER_FORBIDDEN_NAMES`), and no two inners may create the same one.

## Where the Names Meet
The suffix `_instance` is added by the property builder, to the name that `create_names` made, so the names
meet on the composite instance and not between the classes. For the inners `Age` and `AgeInstance` the
instance gets `age`, `age_instance` (the instance of `Age`) and `age_instance` again (the value of
`AgeInstance`).

## Fast Path
A free name is the normal case, so one condition decides and the two `validate_…` calls run only when it
failed. The function itself raises nothing; the two checks hold the cards.
"""
