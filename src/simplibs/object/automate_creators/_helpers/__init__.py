from simplibs.constant.shared_api import process_validate
# Inners
from .process_decompose import process_decompose
from .calculate_default import calculate_default
from .process_logic import process_logic
from .load_parameters_from_inners import load_parameters_from_inners
from .read_callable_form import read_callable_form


_DESIGN_NOTES = """
# Sub-Package: automate_creators / _helpers

## Purpose
The steps of the creators of composite classes.

## Internal Components Registry

| Component                     | Type      | Description                                                                                |
| :---------------------------- | :-------- | :----------------------------------------------------------------------------------------- |
| `process_validate`            | Re-export | Re-exported from `simplibs-constant`.                                                      |
| `process_decompose`           | Function  | Turns the `decompose` argument into a function `(cls, value)`.                             |
| `calculate_default`           | Function  | Calculates the initial default value of a composite object by invoking its logic function. |
| `process_logic`               | Function  | Turns the `logic` argument into a function `(cls, *inners)`.                               |
| `load_parameters_from_inners` | Function  | Extracts logic parameter defaults from a tuple of inner component blueprint classes.       |
| `read_callable_form`          | Function  | Tells the short form of `logic` or `decompose` from the full one, by the signature.        |
| `_validations`                | Folder    | The errors of the helpers.                                                                 |
"""
