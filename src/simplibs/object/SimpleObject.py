from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base import SimpleBase
from simplibs.constant import SimpleConstant
# Inners
from ._constants import COMPOSITE_RESERVED_NAMES
from .SimpleObjectMetadata import SimpleObjectMetadata
from .protocols.methods import LogicSignature, P, R
from ._methods import calculate_value as _calculate_value
from ._methods import decompose_value as _decompose_value
# Annotations
if TYPE_CHECKING:
    from .protocols import SimpleObjectProtocol, ValidTypes, InnersTuple


class SimpleObject(SimpleConstant):
    """Base class of every composite: a value made of inner constants or composites.

    Declare `_inners` and a classmethod `_logic` that calculates the value from the inners' values.
    Optionally declare `_decompose` (the reverse) and `_validate` (a rule). The class creates instances
    whose inners are reachable as attributes and update the whole tree when one of them changes.

    Attributes:
        _type: The type of the composite's value.
        _inners: The inner classes, in the order of the parameters of `_logic`.
    """

    __metadata_process__ = SimpleObjectMetadata
    __core_class__ = True
    __instantiable__ = False

    # Names a declarative class may not define, and the names closed for writing once it is finished
    __blueprint_reserved_names__ = (
        SimpleBase.__blueprint_reserved_names__
        | (COMPOSITE_RESERVED_NAMES - {"_type", "_default", "_validate", "_inners", "_logic", "_decompose", "__slots__"})
    )
    __declarative_names__ = SimpleConstant.__declarative_names__ | {"_inners", "_logic", "_decompose"}

    _type: "ValidTypes" = UNSET
    _inners: "InnersTuple" = UNSET

    @classmethod
    def _logic(
        cls,
        *args,
        **kwargs,
    ) -> Any:
        """Calculate the value from the inners' values; override it, with one parameter per inner."""
        return UNSET

    @classmethod
    def _decompose(
        cls,
        value: Any,
    ) -> Any:
        """Split a value into one item per inner; override it to allow assigning a value."""
        return UNSET

    @classmethod
    def _validate(
        cls,
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool | None:
        """The rule of the composite's value; override it. The default accepts every value.

        Return `False` (or call `bool_or_raise_validate_error`) to reject a value; `True` or `None` accept it.
        """
        return True

    @classmethod
    def calculate_value(
        cls: LogicSignature[P, R],
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> R:
        """Calculate the composite's value from the inners' values.

        Args:
            *args: Values of the inners, in the order of `_inners`.
            **kwargs: Values of the inners, by name.

        Returns:
            The result of `_logic`; an omitted or `None` inner takes its default.

        Raises:
            SimpleRuntimeError: Too many positional arguments, a duplicate or unknown parameter
                (also a `ValueError`), or an invalid value.
        """
        return _calculate_value(cls, *args, **kwargs)

    @classmethod
    def decompose_value(
        cls: "SimpleObjectProtocol",
        value: Any,
    ) -> Any:
        """Split a value into the values of the inners.

        Args:
            value: A value of the composite's type.

        Returns:
            The tuple that `_decompose` returns, one item per inner.

        Raises:
            SimpleRuntimeError: The composite cannot decompose (also a `TypeError`), the value is invalid, or
                `_decompose` returns anything but a tuple with one item per inner (also a `ValueError`).
        """
        return _decompose_value(cls, value)


_DESIGN_NOTES = """
# SimpleObject — The Base of Composites

## Purpose
The composite layer: a `SimpleConstant` whose value is calculated from inners. The class only holds the
declaration points and two public classmethods; the work is in `_methods/` and in the metadata.

## Declaration Points

| Attribute | Role |
| :-------- | :--- |
| `_inners` | The inner classes; checked by `process_inners` |
| `_logic` | Calculates the value from the inners; verified and run once by `process_classmethod` |
| `_decompose` | The way back from a value to the inners; it may round (the composite then holds what `_logic` gives for the parts); without it the composite cannot be assigned a value |
| `_validate` | The rule, as in the constant layer |

## Methods
`calculate_value` and `decompose_value` call the functions of `_methods/`; `validate`, `normalize` and the
others are inherited from `SimpleConstant`.
"""
