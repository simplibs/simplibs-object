from typing import TypeAlias, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ..classes import SimpleClassLike

InnersTuple: TypeAlias = tuple["SimpleClassLike", ...]
"""The inner classes of a composite, in order."""
