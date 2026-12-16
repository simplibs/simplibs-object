from typing import Any, Iterable, TYPE_CHECKING
# Outers
from ..BulkCase import BulkCase
# Inners
from ._validations import raise_bulk_item_is_not_bulk_dict
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike, SimpleInstanceLike


def create_simple_object_bulk_from_bulk_case_class(
    bulk_dicts: Iterable[BulkCase],
) -> list["SimpleClassLike | SimpleInstanceLike"]:
    """Create many classes or instances from `BulkCase` specifications.

    Args:
        bulk_dicts: The `BulkCase` instances.

    Returns:
        The created classes or instances, in the order of the input.

    Raises:
        SimpleRuntimeError: If an item is not a `BulkCase`.
    """

    # 1. The results
    results: list[Any] = []

    # 2. Every item
    for index, item in enumerate(bulk_dicts):
        # 2.1 It has to be a BulkCase
        if not isinstance(item, BulkCase):
            raise_bulk_item_is_not_bulk_dict(item, index)

        # 2.2 Create the class or the instance
        results.append(item.create_simple_object())

    # 3. The results
    return results


_DESIGN_NOTES = """
# create_simple_object_bulk_from_bulk_case_class — The Engine of Bulk Creation

## Purpose
Every other runner ends here: it turns its input into `BulkCase` instances and hands them over. This one checks
each item and asks it to create its class or instance.

## Notes
- The result is a list, in the order of the input.
"""
