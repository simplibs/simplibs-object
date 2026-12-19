from typing import Any

import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.exception.testing import assert_exception_function
from simplibs.randomize import LocalRegistry
from simplibs.object.testing.tools._validations import validate_registry_is_randomize_registry_base

NOT_REGISTRIES = [
    pytest.param(5, id="number"),
    pytest.param("registry", id="text"),
    pytest.param({}, id="dict"),
    pytest.param(object(), id="object"),
]


@pytest.mark.parametrize("candidate", NOT_REGISTRIES)
def test_validate_registry_is_randomize_registry_base_contract(subtests: Any, candidate) -> None:
    exc = assert_exception_function(
        subtests,
        validate_registry_is_randomize_registry_base,
        invalid_params=(candidate,),
        valid_params=(LocalRegistry(),),
        exception_type=SimpleRuntimeError,
        error_name="OBJECT_RANDOMIZE_REGISTRY_IS_RANDOMIZE_REGISTRY_BASE_ERROR",
        label="registry",
        expected="None or an instance inheriting from RegistryBase (e.g. LocalRegistry).",
        value=type(candidate).__name__,
        problem=(
            "Provided registry parameter is not a valid simplibs-randomize registry instance.",
            "Custom randomizer lookup requires a compatible RegistryBase container.",
        ),
        context=(
            f"Received registry argument: {candidate!r}.",
            f"Received type: '{type(candidate).__name__}'",
        ),
        how_to_fix=(
            "Pass None to use default global RANDOMIZERS registry.",
            "Pass a valid LocalRegistry instance created via simplibs.randomize.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)


def test_none_means_the_global_registry() -> None:
    validate_registry_is_randomize_registry_base(None)
