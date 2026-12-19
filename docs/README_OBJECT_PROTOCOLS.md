# 🏷️ `object/protocols` — Types for Your Signatures

The shapes of the classes, the instances and the metadata of this library, written as `typing.Protocol`
classes and short aliases. They exist for **annotations**: a function that takes "any composite class"
or "any instance of a composite" says so with one name, and a type checker knows which attributes it
may use. The protocols of `simplibs-base` and `simplibs-constant` that this layer builds on are
re-exported, so one import serves all three layers.

```python
from simplibs.object import create_simple_object
from simplibs.object.protocols import SimpleClassLike, SimpleInstanceLike, InnersTuple

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_simple_object("Area", inners=(Width, Height), logic=lambda width, height: width * height)
```

## A note on the names `…Like` and `…Type`

Two names mean the same shape in two layers, and both are kept so that the layers above can pick the one
they need. `SimpleClassLike` and `SimpleInstanceLike` are **this** layer (a composite class and an
instance of one); `SimpleClassType` and `SimpleInstanceType` are the layer **below** (a constant class
and an instance of one). They are aliases of the longer names in the tables, not new classes.

## A note on what is checked at run time

The protocols are for static typing. The protocols of **classes** and of the **metadata**, and
`InstanceBaseProtocol`, can also be given to `isinstance` (they are `runtime_checkable`); the protocols
of the **atom and composite instances** (`AtomInstanceProtocol`, `CompositeInstanceProtocol`,
`SimpleObjectInstanceProtocol`) are not, and `isinstance` with them raises `TypeError`. The result of a run-time check tells whether the **shape** is there, not whether the object came
from this library. Use the classes of the library (`SimpleObject`, `SimpleConstant`) for such a question
and the protocols for annotations.

---

## 🧭 Table of Contents

* [Aliases](#aliases)
* [Classes](#classes)
* [Metadata](#metadata)
* [Instances](#instances)
* [Methods](#methods)
* [Quick reference — all 23](#quick-reference--all-23)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-protocols--types-for-your-signatures)

---

### Aliases

Short names for the containers that the metadata holds.

| Name | Is | Description |
|------|----|-------------|
| `InnersTuple` | `tuple[SimpleClassLike, ...]` | The inner classes of a composite, in order. |
| `InnersMap` | `dict[str, SimpleClassLike]` | The inner classes by name. |
| `NamesTuple` | `tuple[str, ...]` | Names in order. Re-exported from [`simplibs-base`](https://pypi.org/project/simplibs-base/). |
| `NamesSet` | `set[str]` | A set of names. Re-exported from `simplibs-base`. |
| `PathTuple` | `tuple[str, ...]` | The names that lead to a node of the tree. Re-exported from [`simplibs-constant`](https://pypi.org/project/simplibs-constant/). |
| `ValidTypes` | `type \| tuple \| union` | What `_type` may be: `int`, `int \| str`, `(int, str)`. Re-exported from `simplibs-constant`. |

```python
from simplibs.object.protocols import InnersTuple

Area.meta.inners              # -> (Width, Height)   an InnersTuple
```

[▲ Back to top](#-table-of-contents)

---

### Classes

| Name | Shape |
|------|-------|
| `SimpleObjectProtocol` | A composite class: `_inners`, `_logic`, `_decompose`, `calculate_value`, `decompose_value`, and everything of a constant class. |
| `SimpleObjectMembersProtocol` | The members of a composite class that its **instance** has too, without the call of the class; the part that `SimpleObjectProtocol` and `CompositeInstanceProtocol` share. |
| `SimpleClassLike` | The same, under the name of the layer. |
| `SimpleClassType` | A constant class: `_type`, `_default`, `_validate`, `validate`, `normalize`, `meta`. Alias of `SimpleConstantProtocol`. |

```python
from simplibs.object.protocols import SimpleClassLike, SimpleClassType

isinstance(Area, SimpleClassLike)     # -> True
isinstance(Width, SimpleClassLike)    # -> False   a constant has no `_inners`
isinstance(Width, SimpleClassType)    # -> True
```

[▲ Back to top](#-table-of-contents)

---

### Metadata

| Name | Shape |
|------|-------|
| `SimpleObjectMetadataProtocol` | The metadata of a composite class: what a constant has, plus `inners`, `inners_map`, `inners_params_name`, `logic`, `decompose`, `is_decomposable`, `names_unique` and the composite base classes. |
| `SimpleMetadataLike` | The same, under the name of the layer. |

```python
from simplibs.object.protocols import SimpleMetadataLike

isinstance(Area.meta, SimpleMetadataLike)   # -> True
```

The attributes are described in [`meta`](README_OBJECT_SIMPLEOBJECT.md#meta).

[▲ Back to top](#-table-of-contents)

---

### Instances

| Name | Shape |
|------|-------|
| `InstanceBaseProtocol` | What every instance has: `meta`, `init_mixins` and its class. |
| `AtomInstanceProtocol` | An instance that holds one value (an atom). |
| `CompositeInstanceProtocol` | An atom that also knows its inners: `_compose` (the value from the inners as a write will leave them), `set_inners` (mutable instances only) and the inner attributes. For static typing only. |
| `SimpleInstanceBaseProtocol` | The markers of a generated instance class: `__is_constant__`, `__is_mutable__`, `__mixins__`. |
| `SimpleObjectInstanceProtocol` | An instance made by calling a composite class: a composite with the base markers. |
| `SimpleInstanceLike` | The same, under the name of the layer. |
| `SimpleInstanceType` | An instance made by calling a constant class: an atom with the base markers. |

```python
from simplibs.object.protocols import InstanceBaseProtocol


def describe(instance: InstanceBaseProtocol) -> str:
    return instance.meta.class_name


describe(Area())              # -> 'Area'
isinstance(Area(), InstanceBaseProtocol)   # -> True
```

[▲ Back to top](#-table-of-contents)

---

### Methods

| Name | Kind | Description |
|------|------|-------------|
| `ClassMethodProtocol` | Protocol | A method bound to its class: `__func__`, `__self__` and the call. |
| `LogicSignature` | Protocol | A class whose `_logic` has the parameters `P` and returns `R`; it lets `calculate_value` take the signature of `_logic`. |
| `P` | `ParamSpec` | The parameters of `_logic`. |
| `R` | `TypeVar` | The return value of `_logic`. |

[▲ Back to top](#-table-of-contents)

---

### Quick reference — all 23

| Group | Count | Names |
|-------|-------|-------|
| Aliases | 6 | `InnersMap`, `InnersTuple`, `NamesSet`, `NamesTuple`, `PathTuple`, `ValidTypes` |
| Classes | 4 | `SimpleObjectProtocol`, `SimpleObjectMembersProtocol`, `SimpleClassLike`, `SimpleClassType` |
| Metadata | 2 | `SimpleObjectMetadataProtocol`, `SimpleMetadataLike` |
| Instances | 7 | `InstanceBaseProtocol`, `AtomInstanceProtocol`, `CompositeInstanceProtocol`, `SimpleInstanceBaseProtocol`, `SimpleObjectInstanceProtocol`, `SimpleInstanceLike`, `SimpleInstanceType` |
| Methods | 4 | `ClassMethodProtocol`, `LogicSignature`, `P`, `R` |

---

### Errors of this package

It raises no cards of its own: a protocol is a type, and nothing in it runs.

[⬅️ Back to main README](../README.md#-protocols--types-for-your-signatures)
