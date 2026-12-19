from typing import Any
# Inners
from .BulkCase import BulkCase
from ._validations import raise_bulk_unrecognized_item, raise_bulk_unsupported_source
from .specific_bulks import (
    create_simple_object_bulk_from_bulk_case_class,
    create_simple_object_bulk_from_csv,
    create_simple_object_bulk_from_dicts,
    create_simple_object_bulk_from_json,
    create_simple_object_bulk_from_table,
    create_simple_object_bulk_from_yaml,
)


def create_simple_object_bulk(
    source: Any,
) -> list[Any]:
    """Create many classes or instances at once; the form of the input decides how it is read.

    Args:
        source: A list or tuple of `BulkCase` instances, of dicts or of table rows; or a string with JSON,
            YAML or CSV (CSV when the first line has `class_name` and a `,` or `;`; JSON when it starts
            with `[`; anything else is read as YAML).

    Returns:
        The created classes or instances.

    Raises:
        SimpleRuntimeError: If the input, or the first item of a sequence, has no supported form, or the
            chosen runner finds it invalid.
    """

    # 1. A sequence: the first item decides
    if isinstance(source, (list, tuple)):
        # 1.1 An empty sequence creates nothing
        if not source:
            return create_simple_object_bulk_from_dicts([])

        first_item = source[0]

        # 1.2 BulkCase instances
        if isinstance(first_item, BulkCase):
            return create_simple_object_bulk_from_bulk_case_class(tuple(source))

        # 1.3 Dictionaries
        if isinstance(first_item, dict):
            return create_simple_object_bulk_from_dicts(source)

        # 1.4 Rows of a table
        if isinstance(first_item, (list, tuple)):
            return create_simple_object_bulk_from_table(source)

        # 1.5 Anything else
        raise_bulk_unrecognized_item(first_item)

    # 2. A string: the start of the text decides
    if isinstance(source, str):
        cleaned = source.strip()

        # 2.1 JSON starts with a bracket
        if cleaned.startswith("["):
            return create_simple_object_bulk_from_json(cleaned)

        # 2.2 CSV has `class_name` and a separator in its first line
        first_line = cleaned.splitlines()[0] if cleaned else ""
        if first_line.strip().strip('"') == "class_name" or (
            "class_name" in first_line and ("," in first_line or ";" in first_line)
        ):
            return create_simple_object_bulk_from_csv(cleaned)

        # 2.3 The rest is read as YAML
        return create_simple_object_bulk_from_yaml(cleaned)

    # 3. Neither a sequence nor a string
    raise_bulk_unsupported_source(source)


_DESIGN_NOTES = """
# create_simple_object_bulk — Bulk Creation of Classes

## Purpose
One entrance for many forms of input. It recognizes the form and hands the input to the runner for it, so
the caller does not have to choose.

## Example
All these calls give the same result:

```python
create_simple_object_bulk([{"class_name": "MyConstant", "default": 100}])
create_simple_object_bulk('[{"class_name": "MyConstant", "default": 100}]')
create_simple_object_bulk([["MyConstant", 100]])
```

A runner can be called directly, when the caller wants certainty without the recognition:
`create_simple_object_bulk_from_json('[{"class_name": "MyConstant", "default": 100}]')`.

## Notes
- The recognition is by the start of the input: the first item of a sequence, the first character or the first
  line of a string. The YAML runner is the fallback for a string.
- `BulkCase` is imported at the top: the runner for `BulkCase` instances no longer needs a local import.
"""
