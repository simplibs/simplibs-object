from typing import TypeAlias, TYPE_CHECKING
# Annotations
if TYPE_CHECKING:
    from ..classes import SimpleClassLike

InnersMap: TypeAlias = dict[str, "SimpleClassLike"]
"""The inner classes by `name_snake`."""
