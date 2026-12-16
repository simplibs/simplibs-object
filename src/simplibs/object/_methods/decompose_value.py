from typing import TYPE_CHECKING, Any
# Outers
from .._validations import raise_class_not_decomposeable, validate_decompose_result
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleObjectProtocol


def decompose_value(
    cls: "SimpleObjectProtocol",
    value: Any,
) -> Any:
    """Split a value of a composite into the values of its inners.

    Args:
        cls: The composite class.
        value: A value of the composite's type.

    Returns:
        The tuple that `_decompose` returns, one item per inner.
    """

    # 1. A composite that cannot decompose refuses
    if not cls.meta.is_decomposeable:
        raise_class_not_decomposeable(cls.meta)

    # 2. The value has to be valid
    cls.validate(value)

    # 3. Run `_decompose`
    outcome = cls.meta.decompose(value)

    # 4. One item per inner, in a tuple
    if not (isinstance(outcome, tuple) and len(outcome) == len(cls.meta.inners)):
        validate_decompose_result(cls, value, outcome)

    # 5. The result
    return outcome


_DESIGN_NOTES = """
# decompose_value — From a Value to the Inners

## Purpose
The body of the classmethod `SimpleObject.decompose_value`; the setter of a composite uses the same
method to push a value down into the inners.

## When It Refuses
`is_decomposeable` is true only when the class defines `_decompose` and every inner composite is
decomposeable as well. Otherwise `raise_class_not_decomposeable` ends the call.

## The Result Is Checked
A result that is not a tuple with one item per inner ends the call in `validate_decompose_result`; without
it the items would be cut or left out silently when they are pushed into the inners.
"""
