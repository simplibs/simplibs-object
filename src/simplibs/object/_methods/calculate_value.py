from typing import TYPE_CHECKING, Any
# Inners
from ._process_calculate_value_params import _process_calculate_value_params
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleObjectProtocol


def calculate_value(
    cls: "SimpleObjectProtocol",
    *args,
    **kwargs,
) -> Any:
    """Calculate the value of a composite from its inners' values.

    Args:
        cls: The composite class.
        *args: Values of the inners, in the order of `_inners`.
        **kwargs: Values of the inners, by name.

    Returns:
        The result of `_logic`; an omitted or `None` inner takes its default.

    Raises:
        SimpleBaseError: The result does not pass the rule of the composite (`_validate`).
    """

    # 1. Check the arguments and complete them with defaults
    params_dict = _process_calculate_value_params(cls, *args, **kwargs)

    # 2. Run `_logic` with the checked values
    outcome = cls.meta.logic(**params_dict)

    # 3. The result has to pass the rule, as the value of an instance would
    cls.validate(outcome)

    # 4. The result
    return outcome


_DESIGN_NOTES = """
# calculate_value — The Value of a Composite

## Purpose
The body of the classmethod `SimpleObject.calculate_value`. It lets a user ask what a composite
would hold for given inner values, without creating an instance.

## Defaults
An inner that is omitted or given as `None` takes the default of its class, so a partial call works.

## The Rule
The result is checked by `_validate` of the composite, so the method never returns a value that an instance of
the class could not hold.
"""
