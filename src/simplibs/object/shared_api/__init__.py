# Outers
from ..property_builders import create_properties_for_inner

__all__ = [
    "create_properties_for_inner",
]


_DESIGN_NOTES = """
# Shared API Sub-Package

## Purpose
What a layer built on `object` may import from it, in one place. `simplibs-mixins` builds the properties of
its own mixins from these parts, and it does not reach into the folders of this library by their paths.

## Not Exported From the Root
The root of the library is for the people who write composite classes. This folder is for the people who
write layers, so it has its own entrance (`from simplibs.object.shared_api import ...`) and its own
`__all__`. It follows the same rule as `shared_api` in `simplibs-constant`.

## Internal Components Registry

| Component                     | Type     | Description                                    |
| :---------------------------- | :------- | :--------------------------------------------- |
| `create_properties_for_inner` | Function | The two properties of one inner of a composite. |
"""
