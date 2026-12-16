from typing import Any

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.exception.testing import assert_exception_function
from simplibs.sentinels import UNSET
from simplibs.object.metadata.init_processors.inners._validations import raise_inners_not_defined

ACCEPTABLE = (
    "Acceptable definition:",
    "class Area(SimpleObject):",
    "    _inners = (FirstElement, SecondElement)",
)


def test_raise_inners_not_defined_contract(subtests: Any, area_class) -> None:
    exc = assert_exception_function(
        subtests,
        raise_inners_not_defined,
        invalid_params=(area_class,),
        exception_type=SimpleDefinitionError,
        error_name="OBJECT_INNERS_NOT_DEFINED_ERROR",
        label="_inners",
        value=UNSET,
        expected="Explicit '_inners' tuple",
        problem="Class 'Area' does not define '_inners'.",
        context="Area._inners validation",
        how_to_fix=(
            "Define '_inners' inside class 'Area'.",
            "Example:",
        ) + ACCEPTABLE,
        exception=AttributeError,
        verbose=False,
    )

    # Catchable as the standard type it wraps
    assert isinstance(exc, AttributeError)
