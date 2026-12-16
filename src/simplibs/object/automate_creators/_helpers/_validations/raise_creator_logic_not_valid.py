from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleDefinitionError


def raise_creator_logic_not_valid(
    logic: Any,
    class_name: str,
    params_name: tuple[str, ...],
) -> NoReturn:
    """Raise the error for a `logic` argument that the creator cannot use as a rule.

    Args:
        logic: What was passed as `logic`.
        class_name: The name of the composite class that is being created.
        params_name: The names of the inners, which are the parameters of the rule.
    """

    # 1. What the creator would accept
    short_params = ", ".join(params_name)
    full_params = ", ".join(("cls", *params_name))

    # 2. The card
    raise SimpleDefinitionError(
        error_name="OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR",
        label="logic",
        value=logic,
        expected=f"A callable with {len(params_name)} positional argument(s), or a function '({full_params})'.",
        problem=f"The 'logic' argument of the composite '{class_name}' cannot be used as a rule.",
        context=f"Dynamic creator for the composite class '{class_name}'.",
        how_to_fix=(
            "Pass a callable that takes the values of the inners and returns the value of the composite.",
            f"Short form: any callable with one positional argument per inner, e.g. 'lambda {short_params}: ...'.",
            f"Full form: a function '({full_params})', as '_logic' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_creator_logic_not_valid — The Rule Passed to the Creator Is Not Usable

## Purpose
`create_object_class` accepts `logic` in two forms (see `process_logic` and `read_callable_form`). Anything
else ends here, with one card that names both forms and the parameters of this class, instead of a bare
`AttributeError` or a failed dry run from the inside.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR`.
"""
