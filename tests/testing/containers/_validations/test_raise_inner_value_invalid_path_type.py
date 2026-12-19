from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.testing.containers._validations import raise_inner_value_invalid_path_type

ROWS = [
    # (the whole path, the segment that is not a text, the name of its type)
    pytest.param(("address", 5), 5, "int", id="number-in-tuple"),
    pytest.param(["a", None, "c"], None, "NoneType", id="none-in-list"),
    pytest.param((1.5,), 1.5, "float", id="float-alone"),
]


@pytest.mark.parametrize(("path", "part", "type_name"), ROWS)
def test_raise_inner_value_invalid_path_type_contract(subtests: Any, path, part, type_name) -> None:
    exc = assert_exception_function(
        subtests,
        raise_inner_value_invalid_path_type,
        invalid_params=(path, part),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_TESTING_INNER_VALUE_INVALID_PATH_TYPE_ERROR",
        label="path",
        expected="A string or sequence of string attribute identifiers.",
        value=type_name,
        problem=(
            "One or more segments in the provided path are not string identifiers.",
            f"Encountered invalid path segment: {part!r} of type '{type_name}'.",
        ),
        context=(
            f"Full path argument provided: {path!r}.",
            f"Invalid segment item: {part!r}",
        ),
        how_to_fix=(
            "Ensure all path segments are valid string property names.",
            "If using a tuple/list path, pass tuples of strings like ('address', 'city', 'zip').",
            "Do not pass integers, objects, or non-string types within the path sequence.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
