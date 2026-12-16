from typing import TypeVar, ParamSpec, Protocol

P = ParamSpec("P")
"""The parameters of `_logic`."""

R = TypeVar("R")
"""The return type of `_logic`."""


class LogicSignature(Protocol[P, R]):
    """A class whose `_logic` has the parameters `P` and returns `R`; lets `calculate_value` share its signature."""

    @classmethod
    def _logic(
        cls,
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> R:
        """The logic, with the parameters of the inners."""
        ...


_DESIGN_NOTES = """
# LogicSignature — The Signature of `_logic`

## Purpose
`P` and `R` are the parameters and the return type of `_logic`. `LogicSignature[P, R]` is a class that has such
a `_logic`, so `calculate_value` can take over the same signature for a type checker.

## Notes
- They are for annotations only; nothing in the library calls them.
"""
