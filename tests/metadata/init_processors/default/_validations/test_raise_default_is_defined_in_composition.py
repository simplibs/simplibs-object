from typing import Any

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.object.metadata.init_processors.default._validations import raise_default_is_defined_in_composition


def test_raise_default_is_defined_in_composition_contract(subtests: Any, area_class) -> None:
    exc = assert_exception_function(
        subtests,
        raise_default_is_defined_in_composition,
        invalid_params=(area_class,),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_DEFAULT_DEFINED_IN_COMPOSITION_ERROR",
        label="_default",
        expected="A composite class without '_default'.",
        problem="The composite class 'Area' defines '_default', which is forbidden.",
        context="Metadata validation for: Area._default",
        how_to_fix=(
            "Remove '_default' from the class definition.",
            "Composite objects compute their value via '_inners' and '_logic'.",
            "If this class is meant to be a constant, remove '_inners' and '_logic'.",
        ),
        exception=TypeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, TypeError)
