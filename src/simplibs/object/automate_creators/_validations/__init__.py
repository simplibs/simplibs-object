from simplibs.constant.shared_api import validate_constant_has_default, validate_class_name_is_str
# Inners
from .validate_composite_has_logic import validate_composite_has_logic
from .validate_composite_has_not_default import validate_composite_has_not_default
from .validate_constant_has_not_decompose import validate_constant_has_not_decompose
from .validate_constant_has_not_logic import validate_constant_has_not_logic
from .validate_composite_has_inners import validate_composite_has_inners


_DESIGN_NOTES = """
# Sub-Package: automate_creators / _validations

## Purpose
The checks of the arguments of the creators.

## Internal Components Registry

| Component                             | Type      | Description                                                                                     |
| :------------------------------------ | :-------- | :---------------------------------------------------------------------------------------------- |
| `validate_constant_has_default`       | Re-export | Re-exported from `simplibs-constant`.                                                           |
| `validate_class_name_is_str`          | Re-export | Re-exported from `simplibs-constant`.                                                           |
| `validate_composite_has_logic`        | Function  | Validates that a composite object class definition provides a valid logic calculation callable. |
| `validate_composite_has_not_default`  | Function  | Validates that a composite object class definition does not provide a static default value.     |
| `validate_constant_has_not_decompose` | Function  | Validates that a constant leaf class definition does not provide a decomposition handler.       |
| `validate_constant_has_not_logic`     | Function  | Validates that a constant leaf class definition does not provide a logic calculation rule.      |
| `validate_composite_has_inners`       | Function  | Validates that a composite object class definition provides a valid tuple of inner components.  |
"""
