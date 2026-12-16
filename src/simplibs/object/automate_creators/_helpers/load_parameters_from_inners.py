from typing import Any, TYPE_CHECKING
from simplibs.constant import SimpleConstant
# Outers
from ..._constants import INNER_FORBIDDEN_NAMES
# Inners
from ._validations import (
    raise_inner_is_not_simple_constant_subclass,
    raise_inner_name_is_reserved,
    raise_inners_is_not_tuple,
)
# Annotations
if TYPE_CHECKING:
    from simplibs.base.protocols import SimpleClassType


def load_parameters_from_inners(
    class_name: str,
    inners: tuple["SimpleClassType", ...],
) -> dict[str, Any]:
    """Extracts logic parameter defaults from a tuple of inner component blueprint classes.

    Iterates through child ``inners`` classes, validating their type hierarchy, and collects a mapping
    of parameter snake_case names to their declared default values.

    Args:
        class_name: Target composite class name used for diagnostic error context.
        inners: Tuple of inner child component blueprint classes.

    Returns:
        A dictionary mapping snake_case child attribute names to their default values.

    Raises:
        SimpleDefinitionError: If inners is not a tuple or contains invalid class types.
    """

    # 1. Container Type Boundary Validation
    if not isinstance(inners, tuple):
        raise_inners_is_not_tuple(class_name, inners)

    # 2. Extract Attribute Names & Defaults from Inners
    params: dict[str, Any] = {}

    for inner in inners:

        # 2.1 Validation of descendant ancestors
        # noinspection PyTypeChecker
        if not isinstance(inner, type) or not issubclass(inner, SimpleConstant):
            raise_inner_is_not_simple_constant_subclass(class_name, inner)

        # 2.2 A reserved name, or a keyword, cannot be a parameter of `logic`
        # noinspection PyUnresolvedReferences
        name = inner.meta.name_snake
        if name in INNER_FORBIDDEN_NAMES:
            raise_inner_name_is_reserved(class_name, inner, name)

        # 2.3 Adding a default value
        # noinspection PyUnresolvedReferences
        params[name] = inner.meta.default

    # 3. Return Mapped Parameters Dictionary
    return params


_DESIGN_NOTES = """
# load_parameters_from_inners — Helper Engine

## Purpose
Parses the `inners` tuple of a composite object blueprint to construct a mapping 
of parameter names (`name_snake`) and default values (`default`). This dictionary feeds 
logic signature verification and default value calculation.

## Execution Workflow
1. Validates that `inners` is a tuple via `validate_inners_is_tuple`.
2. Iterates over child entries, verifying that each item is a `SimpleConstant` subclass via `validate_inner_is_simple_constant_subclass`.
3. Refuses a name that the framework reserves or that is a keyword of Python (`raise_inner_name_is_reserved`):
   `process_logic` builds the signature of `logic` from these names with `exec`, and a keyword would end in
   a bare `SyntaxError`.
4. Extracts `inner.meta.name_snake` as dictionary key and `inner.meta.default` as value.
5. Returns the mapped parameters.

## Framework Usage
- Invoked inside `create_object_class` during dynamic composite blueprint generation.
"""
