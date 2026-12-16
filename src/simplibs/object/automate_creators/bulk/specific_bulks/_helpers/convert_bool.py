def convert_bool(
    raw: str | None,
    default: bool = False,
) -> bool:
    """Convert a cell of a switch column to a `bool`.

    Args:
        raw: The text of the cell.
        default: The value for a missing column and for an empty cell: the default of the same field of `BulkCase`.

    Returns:
        `default` for no text or only blanks, else `True` for `true`, `1` or `yes` in any case and `False` for
        everything else.
    """

    # 1. A missing column or an empty cell: the user said nothing, so the default of the field stays
    if raw is None or not raw.strip():
        return default

    # 2. The accepted words
    return raw.strip().lower() in ("true", "1", "yes")


_DESIGN_NOTES = """
# convert_bool — A Cell of a Switch Column

## Purpose
The columns `return_instance`, `as_atom` and `mutable` are switches. Three words turn one on and every other
word turns it off.

## A Silent Cell Keeps the Default of the Field
A column that is not in the header and an empty cell are not an answer, so they give `default`, which the
runner sets to the default of the same field of `BulkCase` (`False`, `False`, `True`). Without it a CSV
with no `mutable` column would make every instance immutable, while the same case in YAML or as a `BulkCase`
is mutable.
"""
