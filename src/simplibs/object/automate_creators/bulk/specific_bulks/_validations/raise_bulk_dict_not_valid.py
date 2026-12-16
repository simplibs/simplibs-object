from typing import NoReturn
from simplibs.base.exceptions import SimpleRuntimeError


def raise_bulk_dict_not_valid(
    index: int,
    unknown: tuple[str, ...],
    missing: tuple[str, ...],
) -> NoReturn:
    """Raise the error for a dictionary that a `BulkCase` cannot be made of.

    Args:
        index: The position of the dictionary in the list.
        unknown: The keys that `BulkCase` does not have as arguments.
        missing: The required keys that the dictionary lacks.
    """

    # 1. What is wrong with it
    faults = []
    if unknown:
        faults.append(f"has keys that BulkCase does not know: {', '.join(repr(key) for key in unknown)}")
    if missing:
        faults.append(f"lacks the required key: {', '.join(repr(key) for key in missing)}")

    # 2. The card
    raise SimpleRuntimeError(
        error_name="OBJECT_BULK_DICT_NOT_VALID_ERROR",
        label="bulk item",
        expected="A dictionary with 'class_name' and only keys that are arguments of BulkCase",
        value=", ".join(unknown + missing),
        problem=f"The dictionary at index {index} " + " and ".join(faults) + ".",
        context="Attempted to perform bulk object generation using 'create_simple_object_bulk_from_dicts'.",
        how_to_fix=(
            "Use only the keys of BulkCase: class_name, default, inners, value_type, validate, logic, decompose, "
            "return_instance, mixins, as_atom, mutable.",
            "Give every dictionary a 'class_name'.",
            "Check the spelling of the keys of a JSON or YAML file.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_bulk_dict_not_valid — A Dictionary That No `BulkCase` Can Be Made Of

## Purpose
The runner for dictionaries checks the keys before it calls `BulkCase(**dictionary)`, so a misspelt key
(`"defualt"`) or a missing `class_name` ends in a card that names the key and the position, not in the bare
`TypeError` of the dataclass.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_BULK_DICT_NOT_VALID_ERROR`. The `value` of the card lists the unknown and the missing keys.
"""
