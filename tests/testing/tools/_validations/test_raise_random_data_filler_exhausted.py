from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.testing.tools._validations import raise_random_data_filler_exhausted


@pytest.mark.parametrize("retries", [1, 5, 100])
def test_raise_random_data_filler_exhausted_contract(subtests: Any, width_class, retries) -> None:
    instance = width_class()

    exc = assert_exception_function(
        subtests,
        raise_random_data_filler_exhausted,
        invalid_params=(instance, retries),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR",
        label="retries",
        expected=f"A valid random value generated within {retries} retry attempt(s).",
        value=f"Exhausted {retries} attempt(s)",
        problem=(
            "Failed to generate a valid, distinct value for instance 'WidthInstance'.",
            f"All {retries} attempt(s) failed setter validation or generated an identical value.",
        ),
        context=(
            "Target instance type: 'WidthInstance'.",
            "Target value type hint: 'int'.",
            "Current instance value: 2",
        ),
        how_to_fix=(
            "Increase the 'retries' parameter count in random_data_filler or randomize_value.",
            "Verify that a custom randomizer is registered for the target value type hint.",
            "Check if the instance setter or validation logic is overly restrictive.",
        ),
        exception=RuntimeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, RuntimeError)


def test_an_object_without_metadata_is_described_by_none() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        raise_random_data_filler_exhausted(object(), 3)

    assert "Target value type hint: 'None'" in caught.value.context
    assert "Current instance value: None" in caught.value.context
