from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleClassLike, ClassMethodProtocol


def validate_composite_default_is_accepted_by_rule(
    calculated_value: Any,
    owner_class: "SimpleClassLike",
    bound_method: "ClassMethodProtocol",
    *,
    default_value: Any,
) -> None:
    """Check that the rule `_validate` does not reject the default that the composite calculates.

    Args:
        calculated_value: What `_validate` returned for the default in the dry run.
        owner_class: The composite class that is being defined.
        bound_method: The method `_validate`, bound to the class.
        default_value: The default that `_logic` calculated from the defaults of the inners.
    """

    # 1. Only a rejection reaches the card
    if calculated_value is False:
        # 1.1 The facts for the message
        class_name = owner_class.__name__

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR",
            label="calculated default",
            value=default_value,
            expected="A calculated default that the rule '_validate' accepts.",
            problem=(
                f"The rule '_validate' of '{class_name}' returned False for the default that '_logic' "
                f"calculates from the defaults of the inners, {default_value!r}."
            ),
            context=f"Metadata validation for: {class_name}._validate",
            how_to_fix=(
                "Change '_validate' so that it accepts the default of the composite.",
                "Or change '_logic' or the defaults of the inners, so that the calculated default is valid.",
                "A composite starts with its calculated default, so that default has to be a valid value.",
            ),
            exception=ValueError,
        )


_DESIGN_NOTES = """
# validate_composite_default_is_accepted_by_rule — The Default Passes Its Own Rule

## Purpose
A composite starts with the value that `_logic` calculates from the defaults of its inners, so that value
has to be one that the rule `_validate` accepts.

## Where It Runs
It is the `outcome_verifier` of the dry run of `_validate`, which `process_classmethod` calls with the
default as its test value. A rule that raises on the default is already reported by the dry run; this
check covers the rule that only returns `False`. `True` and `None` are accepted.

## The Default Comes by Keyword
The outcome verifier gets the result of the dry run, not the value it was run with, and a composite
keeps no `_default` on its class. So `SimpleObjectMetadata` binds the default with `functools.partial`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR`.
"""
