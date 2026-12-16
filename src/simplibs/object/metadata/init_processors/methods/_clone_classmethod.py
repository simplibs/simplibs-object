from typing import TYPE_CHECKING, Callable
from types import FunctionType
# Annotations
if TYPE_CHECKING:
    from ....protocols import ClassMethodProtocol


def _clone_classmethod(
    cm: "ClassMethodProtocol",
) -> classmethod:
    """Make an independent copy of a classmethod.

    Args:
        cm: The bound classmethod to copy.

    Returns:
        A new classmethod with its own function object, without defaults.
    """

    # 1. The function behind the method
    func = cm.__func__

    # 2. A new function with the same code
    new_func: Callable = FunctionType(
        func.__code__,
        func.__globals__,
        name=func.__name__,
        argdefs=None,
        closure=func.__closure__,
    )

    # 3. Copy annotations and attributes; the defaults are left out on purpose
    new_func.__annotations__ = dict(func.__annotations__)
    if func.__dict__:
        new_func.__dict__.update(func.__dict__)

    # 4. Wrap it again
    return classmethod(new_func)


_DESIGN_NOTES = """
# _clone_classmethod — A Copy to Inject Into

## Purpose
`process_classmethod` injects the expected defaults into the method it verifies. A method
inherited from a parent must not change the parent's function, so a subclass that needs verification
gets a copy.

## No Defaults in the Copy
The defaults of the parent's function are the ones that were injected for the parent, not ones the author wrote.
If the copy kept them, `verify_defaults` would take them for the author's own and compare them with the
expectations of the subclass (other inners, other default), and report a mismatch the author never made.
The copy therefore starts without defaults and receives its own from the verification.
"""
