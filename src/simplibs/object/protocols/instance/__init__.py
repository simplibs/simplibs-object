from simplibs.base.protocols import InstanceBaseProtocol, SimpleInstanceBaseProtocol
from simplibs.constant.protocols import AtomInstanceProtocol, SimpleConstantInstanceProtocol
# Inners
from .CompositeInstanceProtocol import CompositeInstanceProtocol
from .SimpleObjectInstanceProtocol import SimpleObjectInstanceProtocol
from .SimpleInstanceLike import SimpleInstanceLike
from .SimpleInstanceType import SimpleInstanceType


_DESIGN_NOTES = """
# Instance Sub-Package

## Purpose
The protocols of an instance of a composite and their aliases.

## Internal Components Registry

| Component                        | Type     | Description                           |
| :------------------------------- | :------- | :------------------------------------ |
| `CompositeInstanceProtocol`      | Protocol | The shape of a composite instance.    |
| `SimpleObjectInstanceProtocol`   | Protocol | A composite with the base markers.    |
| `SimpleInstanceLike`             | Alias    | `SimpleObjectInstanceProtocol`.       |
| `SimpleInstanceType`             | Alias    | `SimpleConstantInstanceProtocol`.     |
| `InstanceBaseProtocol`           | Protocol | Re-exported from `simplibs-base`.     |
| `SimpleInstanceBaseProtocol`     | Protocol | Re-exported from `simplibs-base`.     |
| `AtomInstanceProtocol`           | Protocol | Re-exported from `simplibs-constant`. |
| `SimpleConstantInstanceProtocol` | Protocol | Re-exported from `simplibs-constant`. |
"""
