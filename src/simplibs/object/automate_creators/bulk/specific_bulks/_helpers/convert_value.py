from typing import Any
from simplibs.sentinels import UNSET


def convert_value(
    raw: str | None,
    value_type: Any = UNSET,
) -> Any:
    """Convert a cell of the `default` column to the value that the type of the row asks for.

    Args:
        raw: The text of the cell.
        value_type: The type of the row; `UNSET` when the row names none.

    Returns:
        `UNSET` for an empty cell. With a type: text for `str`, else the number or the `bool` it names, or the
        text when it cannot be read (the creator reports the mismatch). Without a type: an `int`, a `float`
        or the stripped text.
    """

    # 1. An empty cell has no default
    if raw is None or raw.strip() == "":
        return UNSET

    # 2. The text of the cell
    text = raw.strip()

    # 3. The type of the row decides; what cannot be read stays text, and the creator reports it
    if value_type is str:
        return text
    if value_type is bool:
        words = {"true": True, "1": True, "yes": True, "false": False, "0": False, "no": False}
        return words.get(text.lower(), text)
    if value_type in (int, float):
        try:
            return value_type(text)
        except ValueError:
            return text

    # 4. No type: the first type that accepts the text
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


_DESIGN_NOTES = """
# convert_value — A Cell of the `default` Column

## Purpose
A CSV cell is text. This turns it into the value the default most likely was: an integer, a float or the text itself.

## The Type of the Row
When the row names a type, the type decides: `str` keeps the text (`007` stays `007`), `bool` reads
`true`/`false`, `1`/`0` and `yes`/`no`, `int` and `float` read a number. A cell that the type cannot read stays
text, so the creator reports the mismatch with its own card.

## Notes
- An empty cell gives `UNSET`, not `None`, because `None` is a value too.
"""
