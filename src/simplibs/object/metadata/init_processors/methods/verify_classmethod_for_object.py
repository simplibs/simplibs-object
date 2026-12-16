from typing import TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.sentinels import UnsetType
from simplibs.constant.shared_api import (
    exception_info_for_classmethod,
    expected_structure_for_classmethod,
    validate_method_is_callable,
    validate_method_is_classmethod,
)
# Inners
from ._find_core_class import _find_core_class
from ._install_classmethod_clone import _install_classmethod_clone
from ._validations import validate_method_is_defined
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike, ClassMethodProtocol


def verify_classmethod_for_object(
    method_name: str,
    owner_class: "SimpleClassLike",
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
) -> tuple[bool, "ClassMethodProtocol | UnsetType"]:
    """Check or inherit a classmethod of a composite class.

    Args:
        method_name: Name of the method (`_logic`, `_decompose` or `_validate`).
        owner_class: The composite class.
        expected_params: The parameter names, for the example in the fix.
        expected_args_params_count: Positional parameters, for the example in the fix.

    Returns:
        `(need_validations, method)`: whether the signature has to be checked, and the method to use
        (`UNSET` when an optional method is not defined, so there is nothing to run).
    """

    # 1. The nearest core class and the method
    core_class = _find_core_class(owner_class)
    raw_method = owner_class.__dict__.get(method_name, UNSET)
    bound_method = getattr(owner_class, method_name)

    # 2. An undefined `_decompose` is allowed: the composite is then not decomposeable
    if (
        method_name == "_decompose"
        and raw_method is UNSET
        and getattr(bound_method, "__func__", None) is core_class.__dict__["_decompose"].__func__
    ):
        return False, UNSET

    # 3. Defined as a classmethod, or not defined at all
    if (
        raw_method is not UNSET
        and isinstance(raw_method, classmethod)
    ) or raw_method is UNSET:

        if raw_method is not UNSET:
            return True, bound_method

        if method_name == "_validate":
            return False, bound_method

        is_direct_descendant = core_class in owner_class.__bases__
        if not is_direct_descendant:
            need_validations = bool(owner_class.__dict__.keys() & {"_inners", "_type", "_logic"})
            output = (
                _install_classmethod_clone(owner_class, method_name, bound_method)
                if need_validations
                else bound_method
            )
            return need_validations, output

    # 4. Anything else is wrong: collect the facts
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 5. The checks, which end in a card
    validate_method_is_defined(method_name, owner_class, exception_info, expected_structure)
    validate_method_is_callable(raw_method, exception_info, expected_structure)
    validate_method_is_classmethod(raw_method, exception_info, expected_structure)
    return False, UNSET  # pragma: no cover - the checks above always end in a card


_DESIGN_NOTES = """
# verify_classmethod_for_object — Inheriting Methods in a Tree of Classes

## Purpose
The constant layer verifies only methods the class defines itself. A composite can also inherit
`_logic`, `_decompose` and `_validate` from another composite, so this function decides, for each
method, whether it has to be verified again and whether the inherited function must be copied.

## Cases
- `_decompose` that nobody overrode: not defined, so `UNSET` and no checks.
- The class defines the method: verify it.
- Not defined, `_validate`: inherit as it is.
- Not defined, a class that is not a direct child of the core class: if the class itself declares `_inners`,
`_type` or `_logic`, it gets its own copy of the inherited method (set on the class) and the copy is verified
again; otherwise the inherited method is used as it is.
- Not defined, a direct child of the core class: the method is missing, which ends in a card
(`validate_method_is_defined`, the check of this library).

## The Result for the Layer Below
When the method is optional and not defined, the function answers `(False, UNSET)`. `process_classmethod` of the
constant layer takes that as "nothing to verify and run" and returns at once.
"""
