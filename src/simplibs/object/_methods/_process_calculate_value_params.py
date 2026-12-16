from typing import Any, TYPE_CHECKING
# Inners
from ._validations import (
    raise_too_many_positional_args_error,
    raise_duplicate_argument_error,
    raise_unknown_parameter_error,
)
# Annotations
if TYPE_CHECKING:
    from ..protocols import SimpleObjectProtocol


def _process_calculate_value_params(
    cls: "SimpleObjectProtocol",
    *args,
    **kwargs,
) -> dict[str, Any]:
    """Turn positional and keyword arguments into one complete dict by inner name.

    Args:
        cls: The composite class.
        *args: Values of the inners, in order.
        **kwargs: Values of the inners, by name.

    Returns:
        A dict of every inner name and its value; omitted or `None` inners take their default.
    """

    # 1. The inners by name
    inners_map = cls.meta.inners_map

    # 2. Not more positional arguments than inners
    if len(args) > len(inners_map):
        raise_too_many_positional_args_error(
            cls,
            given_count=len(args),
            allowed_count=len(inners_map),
        )

    # 3. Walk the inners in order
    clean_kwargs: dict[str, Any] = {}
    args_iter = iter(args)

    # 3.1 A positional value, or a keyword, or nothing
    for param_name, inner_cls in inners_map.items():
        try:
            value = next(args_iter)
            if param_name in kwargs:
                raise_duplicate_argument_error(cls, param_name)
        except StopIteration:
            value = kwargs.pop(param_name, None)

        # 3.2 Nothing given: the default; otherwise the value must be valid
        if value is None:
            value = inner_cls.meta.default
        else:
            inner_cls.validate(value)
        clean_kwargs[param_name] = value

    # 4. Keywords that matched no inner
    if kwargs:
        raise_unknown_parameter_error(cls, list(kwargs.keys()))

    # 5. The complete dict
    return clean_kwargs


_DESIGN_NOTES = """
# _process_calculate_value_params — The Arguments of `calculate_value`

## Purpose
Private part of `calculate_value`: makes the call forgiving (positional, keyword or omitted) and
strict (no duplicates, no unknown names, valid values) at once.

## Mapping
Positional values are matched with the inners in the order of `_inners`. A positional value and a
keyword for the same inner is an error.
"""
