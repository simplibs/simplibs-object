from typing import Any, Callable, Iterable
# Inners
from .read_callable_form import read_callable_form
from ._validations import raise_creator_logic_not_valid


def process_logic(
    logic: Any,
    params_name: Iterable[str],
    class_name: str,
) -> Callable:
    """Turn the `logic` argument of the creator into a function `(cls, *inners)`.

    Two forms are accepted: the full form `(cls, ...)`, which is returned as it is, and any callable
    with one positional argument per inner, which is wrapped.

    Args:
        logic: The rule as the user passed it.
        params_name: The names of the inners, in order; they become the parameters of the rule.
        class_name: The name of the class that is being created, for the card.

    Returns:
        A function with the signature `(cls, <the names of the inners>)`.
    """

    # 1. The form is decided by the signature
    names = tuple(params_name)
    form = read_callable_form(logic, len(names))

    # 2. Neither form: the card
    if form is None:
        raise_creator_logic_not_valid(logic, class_name, names)

    # 3. The full form: nothing to do
    if form == "full":
        return logic

    # 4. The rule is called by a name that no inner has, or that parameter would hide it
    call_name = "logic"
    while call_name in names:
        call_name += "_"

    # 5. Build the wrapper with the names of the inners as its parameters
    params = ", ".join(("cls", *names))
    src = f"def _logic({params}): return {call_name}({', '.join(names)})"
    namespace: dict[str, Any] = {call_name: logic}
    exec(src, namespace)

    # 6. The wrapper knows the function of the user, so a card can show its code
    wrapper = namespace["_logic"]
    wrapper.__wrapped__ = logic
    return wrapper


_DESIGN_NOTES = """
# process_logic — The Rule of the Creator in Two Forms

## Purpose
`create_simple_object(..., logic=...)` accepts the rule in the short form (one positional argument per inner,
a lambda or any other callable) and in the full form `(cls, ...)`. This function makes the full form out of
either, or ends in a card.

## By Signature, Not by Name
The form is decided by `read_callable_form`, the same way for a lambda and a named function, as in the
constant layer (`process_validate`). A named function with the values only works like a lambda, and a
`functools.partial`, `operator.mul` or an object with `__call__` can be the rule too.

## The Wrapper
The signature of `_logic` has to carry the names of the inners, because the verifier compares them with the
inners, so the wrapper is compiled from source text with `exec`. The names come from the inners that were
already checked against `INNER_FORBIDDEN_NAMES` (no keyword, no `cls`). The rule is called by a name that no
inner has: an inner called `Logic` has the parameter `logic`, which would hide the rule and end in a misleading
"the calculation failed" card from the dry run. With the free name the dry run passes and the class ends in
the right card, because the attribute `_logic` of that inner is reserved.

The wrapper is named `_logic`, so the cards say `_logic`, and it has `__wrapped__`, so the cards that show
the code of the rule find the user's function.
"""
