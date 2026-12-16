import inspect
from types import FunctionType
from typing import Any, Literal


def read_callable_form(
    function: Any,
    short_count: int,
) -> Literal["full", "short"] | None:
    """Tell which of the two forms of a method the callable has, by its signature.

    Args:
        function: What the user passed as `logic` or `decompose`.
        short_count: How many positional arguments the short form takes.

    Returns:
        `"full"` for a plain function `(cls, ...)` with one more argument than the short form,
        `"short"` for a callable that takes exactly `short_count` positional arguments,
        `None` when the callable has neither form (or is not callable at all).
    """

    # 1. Only a callable can have a form
    if not callable(function):
        return None

    # 2. The signature; some built-ins have none
    try:
        signature = inspect.signature(function)
    except (TypeError, ValueError):
        return None

    # 3. A check that the signature takes that many positional arguments
    def takes(count: int) -> bool:
        try:
            signature.bind(*([None] * count))
        except TypeError:
            return False
        return True

    # 4. The full form: a plain function whose first positional parameter is `cls`
    if type(function) is FunctionType:
        first = next(iter(signature.parameters.values()), None)
        if (
            first is not None
            and first.name == "cls"
            and first.kind in (first.POSITIONAL_ONLY, first.POSITIONAL_OR_KEYWORD)
            and takes(short_count + 1)
        ):
            return "full"

    # 5. The short form: anything that takes the values and nothing else
    if takes(short_count):
        return "short"

    # 6. Neither
    return None


_DESIGN_NOTES = """
# read_callable_form — The Form of a Method, Read From the Signature

## Purpose
`create_object_class` accepts `logic` and `decompose` in two forms: the short one, which takes only the
values (`lambda width, height: ...`), and the full one of the class, which starts with `cls`. This function
tells them apart for both, so the two helpers decide by one rule, the way `process_validate` of the
constant layer does.

## By Signature, Not by Name
A lambda and a named function with the same parameters are the same thing. A callable that is not a function
(`operator.mul`, `functools.partial`, an object with `__call__`, a bound method) is read through
`inspect.signature` and can have the short form.

## The Full Form
Only a plain function can have it, because the verifier of the constant layer reads the code object of
`_logic` and `_decompose`. Its first positional parameter has to be named `cls` and it has to take one
argument more than the short form. A function that would also fit the short form, such as `(cls, a, b=3)` for
two inners, is the full form: the name `cls` decides.

## The Short Form
Every other callable that takes exactly `short_count` positional arguments, `*args` included.
`inspect.signature(...).bind` is the test, so a default value, a `*args` and a keyword-only parameter with
a default all count as the code would call it.

## `None`
No form fits (a wrong count of parameters, a keyword-only parameter without a default, a number, a built-in
without a signature). The caller ends it with its own card.
"""
