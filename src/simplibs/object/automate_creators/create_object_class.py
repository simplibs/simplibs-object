from typing import Callable, TYPE_CHECKING
from simplibs.sentinels import UNSET, UnsetType
from simplibs.constant.shared_api import caller_module
from simplibs.constant.shared_api import process_validate, validate_class_name_is_str
# Outers
from .. import SimpleObject
# Inners
from ._helpers.load_parameters_from_inners import load_parameters_from_inners
from ._helpers.process_logic import process_logic
from ._helpers.calculate_default import calculate_default
from ._helpers.process_decompose import process_decompose
from ._validations import validate_composite_has_logic, validate_composite_has_inners
# Annotations
if TYPE_CHECKING:
    from simplibs.base.protocols import SimpleClassType
    from ..protocols import SimpleClassLike


# noinspection PyTypeChecker
def create_object_class(
    class_name: str,
    inners: tuple["SimpleClassType", ...],
    logic: Callable,
    value_type: type | UnsetType = UNSET,
    validate: Callable | UnsetType = UNSET,
    decompose: Callable | UnsetType = UNSET,
    module: str | None = None,
) -> "SimpleClassLike":
    """Dynamically creates a SimpleObject composite subclass.

    Args:
        class_name: Target name of the generated composite class.
        inners: Tuple of inner child component blueprint classes.
        logic: The rule that calculates the value, in one of two forms decided by its signature: any callable
            with one positional argument per inner, or a function `(cls, <inners>)`.
        value_type: Explicit value type override; if UNSET, inferred from logic default result.
        validate: Optional rule of the value: a callable with one positional argument, or the full
            `(cls, value, *, return_bool)`.
        decompose: Optional top-down handler: a callable with one positional argument (the value), or a
            function `(cls, value)`.

    Returns:
        Newly created SimpleObject subclass blueprint.

    Raises:
        SimpleDefinitionError: If class_name is invalid, `inners` or `logic` is missing or unusable (neither
            form), or `logic` fails for the defaults of the inners.
    """

    # 1. Parameter boundary validations
    if not (
        isinstance(class_name, str)
        and class_name.strip()
        and inners not in (None, UNSET)
        and logic not in (None, UNSET)
    ):
        validate_class_name_is_str(class_name)
        validate_composite_has_inners(class_name, inners)
        validate_composite_has_logic(class_name, logic)

    # 2. Extract inner parameter names and defaults
    _params = load_parameters_from_inners(class_name, inners)

    # 3. Normalize logic signature
    _logic = process_logic(logic, _params.keys(), class_name)

    # 4. Infer output value_type if omitted
    if value_type is UNSET:
        _default_value = calculate_default(_logic, tuple(_params.values()))
        value_type = type(_default_value)

    # 5. Prepare class namespace blueprint
    namespace = {
        "__module__": module or caller_module(),
        "_inners": inners,
        "_type": value_type,
        "_logic": classmethod(_logic),
    }

    # 6. Attach normalized validation handler if provided
    if validate is not UNSET:
        _validate = process_validate(validate, class_name)
        namespace["_validate"] = classmethod(_validate)

    # 7. Attach normalized decomposition handler if provided
    if decompose is not UNSET:
        _decompose = process_decompose(decompose, class_name)
        namespace["_decompose"] = classmethod(_decompose)

    # 8. Dynamically instantiate subclass and return
    new_class = type(class_name, (SimpleObject,), namespace)

    return new_class


_DESIGN_NOTES = """
# create_object_class — Creator Engine

## Purpose
Dynamically constructs a `SimpleObject` composite subclass at runtime without requiring explicit 
class blueprint statements. Programmatically builds reactive object tree nodes.

## Execution Workflow
1. Validates `class_name` and ensures `logic` is not `UNSET` via guard functions.
2. Extracts inner component parameter names and default values via `load_parameters_from_inners`.
3. Turns `logic` into a function `(cls, *inners)` via `process_logic`; the form is read from the signature.
4. Executes `calculate_default` to derive the composite default value and infers `value_type` if `UNSET`.
5. Prepares class `namespace` dictionary with `_inners`, `_type`, and `_logic`.
6. Turns and attaches optional `_validate` and `_decompose` using `process_validate` and `process_decompose`; their forms
   are read from the signatures as well, and a callable with no usable form ends in a card of its own.
7. Calls `type(class_name, (SimpleObject,), namespace)` to generate and return the class blueprint.

## Framework Usage
- Called directly by developers or internally via `create_simple_object`.
"""
