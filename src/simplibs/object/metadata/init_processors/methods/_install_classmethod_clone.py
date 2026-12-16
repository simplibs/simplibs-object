from typing import TYPE_CHECKING
# Inners
from ._clone_classmethod import _clone_classmethod
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike, ClassMethodProtocol


def _install_classmethod_clone(
    owner_class: "SimpleClassLike",
    method_name: str,
    inherited_method: "ClassMethodProtocol",
) -> "ClassMethodProtocol":
    """Give the class its own copy of an inherited classmethod.

    Args:
        owner_class: The composite class that inherits the method.
        method_name: Name of the method (`_logic`, `_decompose` or `_validate`).
        inherited_method: The inherited method, bound to the class.

    Returns:
        The copy, bound to the class.
    """

    # 1. The copy becomes the method of the class itself
    setattr(owner_class, method_name, _clone_classmethod(inherited_method))

    # 2. Bound to the class, so it can be called
    return getattr(owner_class, method_name)


_DESIGN_NOTES = """
# _install_classmethod_clone — The Copy Belongs to the Class

## Purpose
`process_classmethod` injects the expected defaults into the function of the method it verifies. A method
inherited from a parent must not change the parent, so the subclass gets a copy. The copy has to be set on the
class (`setattr`) and read back (`getattr`): a bare `classmethod` object cannot be called, and a copy that no
class holds would be verified and then thrown away.

## Side Effect
This is the one place in the verification that changes the class. It is kept in its own function so the
side effect is easy to find.
"""
