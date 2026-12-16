from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.automate_creators.bulk.specific_bulks._validations import raise_bulk_dict_not_valid

ROWS = [
    pytest.param(0, ("colour",), (), "colour", "has keys that BulkCase does not know: 'colour'", id="one-unknown"),
    pytest.param(2, ("a", "b"), (), "a, b", "has keys that BulkCase does not know: 'a', 'b'", id="two-unknown"),
    pytest.param(1, (), ("class_name",), "class_name", "lacks the required key: 'class_name'", id="missing-name"),
    pytest.param(
        5,
        ("defualt",),
        ("class_name",),
        "defualt, class_name",
        "has keys that BulkCase does not know: 'defualt' and lacks the required key: 'class_name'",
        id="both",
    ),
]


@pytest.mark.parametrize(("index", "unknown", "missing", "value", "faults"), ROWS)
def test_raise_bulk_dict_not_valid_contract(subtests: Any, index, unknown, missing, value, faults) -> None:
    exc = assert_exception_function(
        subtests,
        raise_bulk_dict_not_valid,
        invalid_params=(index, unknown, missing),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_BULK_DICT_NOT_VALID_ERROR",
        label="bulk item",
        expected="A dictionary with 'class_name' and only keys that are arguments of BulkCase",
        value=value,
        problem=f"The dictionary at index {index} {faults}.",
        context="Attempted to perform bulk object generation using 'create_simple_object_bulk_from_dicts'.",
        how_to_fix=(
            "Use only the keys of BulkCase: class_name, default, inners, value_type, validate, logic, decompose, "
            "return_instance, mixins, as_atom, mutable.",
            "Give every dictionary a 'class_name'.",
            "Check the spelling of the keys of a JSON or YAML file.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
