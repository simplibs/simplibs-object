import keyword
# Inners
from .COMPOSITE_RESERVED_NAMES import COMPOSITE_RESERVED_NAMES


INNER_FORBIDDEN_NAMES = COMPOSITE_RESERVED_NAMES | frozenset({"init_mixins", "cls"}) | frozenset(keyword.kwlist)
"""Names that the inners of a composite may not produce as attributes, and the keywords of Python."""


_DESIGN_NOTES = """
# INNER_FORBIDDEN_NAMES — Names an Inner May Not Produce

## Purpose
The reserved names of a composite plus `init_mixins` and `cls`. A mixin may define `init_mixins`, but an
inner may not make an attribute with that name.

## `cls`
An inner named `Cls` would be the parameter `cls` of `_logic(cls, ...)` twice, which is a `SyntaxError` for
the class form and for the wrapper that the creator compiles. `cls` is not an attribute of an instance, so
it is not in `COMPOSITE_RESERVED_NAMES`: only the inners may not take it.

## The Keywords of Python
An inner named `From` or `Class` would make the attribute and the parameter `from` or `class`, which
nobody can write in a `_logic` or in an attribute access. So `keyword.kwlist` is part of the set.
"""
