from typing import Any, TYPE_CHECKING
from simplibs.constant.testing import assert_class_inheritance as assert_constant_class_inheritance
from simplibs.exception.testing import maybe_subtest
# Outers
from .... import SimpleObject
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


# noinspection PyTypeChecker
def assert_class_inheritance(
    subtests: Any,
    test_class: "SimpleClassLike",
    *,
    verbose: bool = True,
    intro: str = "",
) -> None:
    """Assert that the tested class derives from `SimpleConstant` or from `SimpleObject`.

    Args:
        subtests: The `subtests` fixture of pytest (or any object that `maybe_subtest` accepts).
        test_class: The class under test.
        verbose: Whether to report the check as a subtest.
        intro: A prefix for the name of the subtest.
    """

    # 1. A class without `_inners` is a constant: the constant-level assert checks it
    if not hasattr(test_class, "_inners"):
        assert_constant_class_inheritance(subtests, test_class, verbose=verbose, intro=intro)
        return

    # 2. A class with `_inners` has to derive from SimpleObject
    subintro = "test_class_inheritance::"
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}test_inheritance_simple_object",
        verbose=verbose,
    ):
        assert isinstance(test_class, type) and issubclass(test_class, SimpleObject), (
            f"Expected {test_class!r} to be a class derived from SimpleObject "
            f"(it defines `_inners`)."
        )


_DESIGN_NOTES = """
# assert_class_inheritance — The Base Class of the Tested Class

## Purpose
The first check of the test kit. A class with no `_inners` is a constant, so the assert of the constant layer
checks it; a class with `_inners` has to derive from `SimpleObject`.

## Notes
- `hasattr(test_class, "_inners")` decides the branch, because `SimpleObject` defines `_inners` (as `UNSET`) and
  `SimpleConstant` does not.
- The constant-level assert is imported under another name, so the two do not meet.
"""
