from typing import Any, Callable
# Inners
from .read_callable_form import read_callable_form
from ._validations import raise_creator_decompose_not_valid


def process_decompose(
    decompose: Any,
    class_name: str,
) -> Callable:
    """Turn the `decompose` argument of the creator into a function `(cls, value)`.

    Two forms are accepted: the full form `(cls, value)`, which is returned as it is, and any callable
    with one positional argument, which is wrapped.

    Args:
        decompose: The handler as the user passed it.
        class_name: The name of the class that is being created, for the card.

    Returns:
        A function with the signature `(cls, value)`.
    """

    # 1. The form is decided by the signature
    form = read_callable_form(decompose, 1)

    # 2. Neither form: the card
    if form is None:
        raise_creator_decompose_not_valid(decompose, class_name)

    # 3. The full form: nothing to do
    if form == "full":
        return decompose

    # 4. The short form: wrap it so that the class is accepted and ignored
    def _decompose(cls: Any, value: Any):
        return decompose(value)

    # 5. The wrapper knows the function of the user, so a card can show its code
    _decompose.__wrapped__ = decompose
    return _decompose


_DESIGN_NOTES = """
# process_decompose — The Handler of the Creator in Two Forms

## Purpose
`create_simple_object(..., decompose=...)` accepts the handler in the short form (one positional argument,
the value; a lambda or any other callable) and in the full form `(cls, value)`. This function makes the full
form out of either, or ends in a card.

## By Signature, Not by Name
The form is decided by `read_callable_form`, as for `logic` and as in the constant layer. A named function
`def (value)` works like a lambda.

## The Wrapper
The wrapper is named `_decompose`, so the cards say `_decompose`, and it has `__wrapped__`, so the cards that
show the code of the handler find the user's function.
"""
