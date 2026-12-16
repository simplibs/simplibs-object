from simplibs.base.protocols.alias_typings import NamesSet, NamesTuple
from simplibs.constant.protocols import PathTuple, ValidTypes
# Inners
from .InnersMap import InnersMap
from .InnersTuple import InnersTuple


_DESIGN_NOTES = """
# Alias Typings Sub-Package

## Purpose
Short names for annotations; the aliases of `base` and `constant` are re-exported.

## Internal Components Registry

| Component     | Type  | Description                           |
| :------------ | :---- | :------------------------------------ |
| `InnersMap`   | Alias | The inner classes by name.            |
| `InnersTuple` | Alias | The inner classes in order.           |
| `NamesSet`    | Alias | Re-exported from `simplibs-base`.     |
| `NamesTuple`  | Alias | Re-exported from `simplibs-base`.     |
| `PathTuple`   | Alias | Re-exported from `simplibs-constant`. |
| `ValidTypes`  | Alias | Re-exported from `simplibs-constant`. |
"""
