# 🧬 `simplibs-object`

[![PyPI](https://img.shields.io/pypi/v/simplibs-object)](https://pypi.org/project/simplibs-object/)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](https://github.com/simplibs/simplibs-object/blob/main/LICENSE)
[![tests](https://github.com/simplibs/simplibs-object/actions/workflows/tests.yml/badge.svg)](https://github.com/simplibs/simplibs-object/actions)

**Declare the parts and the rule once, and get a value that is calculated from the parts, split back into them, and never out of step.**

`simplibs-object` is the composite layer of the simplibs constants. A **composite** is a constant whose value
is not stored but **calculated** from inner constants (or from other composites), and which can take a new value
and **hand it down** to its inners. The tree stays consistent in both directions, immutability reaches every
node, and a mistake in the definition is an error when the class is written, not a surprise at the first use.

```python
from simplibs.object import create_simple_object

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_simple_object(
    "Area",
    inners=(Width, Height),
    logic=lambda width, height: width * height,
    decompose=lambda value: (value // 3, 3),
)

area = Area()
area.value                    # -> 6
area.width = 5
area.value                    # -> 15
area.value = 30
area.width                    # -> 10
```

> The composite layer stands on [`simplibs-constant`](https://pypi.org/project/simplibs-constant/), which gives the
> types, the rules and the immutability of a single value, and on [`simplibs-base`](https://pypi.org/project/simplibs-base/),
> which builds the classes and instances. This library adds the tree.

---

## 🧭 The Core Philosophy

The usual way to keep a derived value is to store it next to its parts and update both by hand. The two
drift apart at the first forgotten line, a "default" list is shared by every object that uses it, and the
rule that ties the parts together lives in a comment. `simplibs-object` takes those traps seriously:

* **One source of truth.** The value of a composite is calculated from its inners and never stored twice, so
  there is nothing to forget to update.
* **Both directions.** A change of an inner reaches the composite; a value given to the composite is split by
  `_decompose` and reaches the inners. The value is checked before anything changes, so a refused write changes nothing.
* **Checked when written.** The class body is verified when the class is made: the names of the inners, the
  parameters of `_logic`, its result for the defaults, and a `_decompose` that does not fit it are errors at that line.
* **A composite is a constant.** Types, `_validate` and immutability work as in `simplibs-constant`; a
  composite can be an inner of another composite, to any depth.
* **Immutable all the way down.** An immutable instance refuses every assignment in its tree, with one error that says why.
* **Hashable defaults only.** A default that could be changed in place (a `list`, a `dict`) is refused, because it
  would be one object shared by every instance.
* **Errors are cards.** Every failure is a structured [`simplibs.exception`](https://pypi.org/project/simplibs-exception/) card: what was expected, what was found, how to fix it.
* **Layers that only look left.** `base` ← `constant` ← `object` — every layer imports only from those before it.

```python
Plain = create_simple_object("Plain", inners=(Width, Height), logic=lambda width, height: width + height)
Plain().value = 7             # -> raises: no `decompose`, so a value cannot be assigned
create_simple_object("Bad", default=1, inners=(Width,), logic=lambda width: width)   # -> raises: a composite takes no default
```

---

## 📦 Installation

```bash
pip install simplibs-object
```

Requires Python 3.11+. Runtime dependencies (installed automatically):
[`simplibs-constant`](https://pypi.org/project/simplibs-constant/) (the constants that a composite is made of),
[`simplibs-base`](https://pypi.org/project/simplibs-base/) (the metadata and instance machinery),
[`simplibs-exception`](https://pypi.org/project/simplibs-exception/) (the error cards),
[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/) (`UNSET`).

Optional extras: `pip install "simplibs-object[testing]"` for the test kit (`pytest` 9 or newer and
[`simplibs-randomize`](https://pypi.org/project/simplibs-randomize/) for the test data tools) and
`pip install "simplibs-object[yaml]"` to create classes from YAML (`PyYAML`).

---

## 🚀 Quick Start in 60 Seconds

### Level 1: A composite in one call

```python
from simplibs.object import create_simple_object

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_simple_object("Area", inners=(Width, Height), logic=lambda width, height: width * height)

Area().value                  # -> 6
Area.calculate_value(4, 5)    # -> 20
Area.calculate_value(height=2)  # -> 4
```

### Level 2: The same, written as a class

```python
from simplibs.constant import SimpleConstant
from simplibs.object import SimpleObject


class Width(SimpleConstant):
    _type = int
    _default = 2


class Height(SimpleConstant):
    _type = int
    _default = 3


class Area(SimpleObject):
    _type = int
    _inners = (Width, Height)

    @classmethod
    def _logic(cls, width, height):
        return width * height

    @classmethod
    def _decompose(cls, value):
        return value // 3, 3

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value > 0


area = Area()
area.value = 30
(area.width, area.height)     # -> (10, 3)
area.value = -3               # -> raises: the rule `_validate` rejects it
```

### Level 3: A tree, and what immutable means

```python
from simplibs.object import create_simple_object

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Depth = create_simple_object("Depth", default=4, value_type=int)
Area = create_simple_object(
    "Area",
    inners=(Width, Height),
    logic=lambda width, height: width * height,
    decompose=lambda value: (value // 3, 3),
)
Volume = create_simple_object(
    "Volume",
    inners=(Area, Depth),
    logic=lambda area, depth: area * depth,
    decompose=lambda value: (value // 4, 4),
)

volume = Volume()
volume.value                  # -> 24
volume.area_instance.width = 5
volume.value                  # -> 60
volume.value = 48
(volume.area, volume.depth)   # -> (12, 4)

frozen = Volume(mutable=False)
frozen.area_instance.width = 9   # -> raises: an immutable tree refuses every node
```

### Level 4: Many classes at once, and a test

```python
from simplibs.object import create_simple_object_bulk

classes = create_simple_object_bulk("class_name,default,value_type\nWidth,2,int\nLabel,box,str")
[cls().value for cls in classes]     # -> [2, 'box']


def test_area(subtests):
    from simplibs.object.testing import InnerValue, assert_simple_object

    assert_simple_object(
        subtests,
        Area,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 5),
        test_reactivity_down=24,
    )
```

---

## 🛠️ Architecture & Package Structure

```
src/simplibs/object/
├── SimpleObject.py        ◄── the base class of every composite
├── SimpleObjectMetadata.py ◄── the metadata of a composite class
├── automate_creators/     ◄── creators of classes, and bulk creation
├── protocols/             ◄── shapes of classes, instances and metadata for annotations
├── testing/               ◄── the test kit: asserts, containers, test data tools
├── shared_api/            ◄── what layers built on this library may import
├── metadata/              ◄── the checks that a class passes when it is written
├── property_builders/     ◄── the properties of the inners and of the value
├── _methods/              ◄── calculate_value and decompose_value
├── _validations/          ◄── errors shared by the methods and the property builders
└── _constants/            ◄── the reserved names
```

The root exports what a person who **writes composite classes** needs: `SimpleObject`, the creators and
`BulkCase`. `protocols` and `testing` have their own entrance, and `shared_api` is for the layers that build on
this one. The folders with an underscore are internal.

```python
from simplibs.object import SimpleObject, create_simple_object, create_object_class   # the class and the creators
from simplibs.object.protocols import SimpleClassLike, SimpleInstanceLike              # types for signatures
from simplibs.object.testing import assert_simple_object, InnerValue                   # the test kit
```

---

## 🏛️ The `SimpleObject` Class

The base class of every composite. You declare `_type`, `_inners` and `_logic`, and optionally `_decompose`
and `_validate`; the library builds the instances, whose inners are attributes and whose tree stays in step.

```python
class SimpleObject(SimpleConstant):
    _type: ValidTypes                       # the type of the value (the creators infer it)
    _inners: tuple[type, ...]               # the inner classes, in the order of the parameters of _logic

    @classmethod
    def _logic(cls, *inners): ...           # calculates the value from the inners
    @classmethod
    def _decompose(cls, value): ...         # optional: splits a value into the inners
    @classmethod
    def calculate_value(cls, *args, **kwargs): ...   # the value for given inners, without an instance
    @classmethod
    def decompose_value(cls, value): ...             # the inners for a given value, without an instance
```

| Instance | What it is |
|----------|------------|
| `Area()` | a mutable composite, with the inners as attributes |
| `Area(mutable=False)` | an instance that refuses every assignment in its tree |
| `Area(as_atom=True)` | the composite seen from outside: a value and no inners |
| `area.value`, `area.width` | the value, and the value of an inner |
| `area.width_instance` | the inner itself, for a deeper tree |
| `Area.meta` | the metadata of the class (inners, default, type, …) |

➡️ Full reference: [README_OBJECT_SIMPLEOBJECT](https://github.com/simplibs/simplibs-object/blob/main/docs/README_OBJECT_SIMPLEOBJECT.md)

---

## 🏭 `automate_creators/` — Make classes from arguments

The creators write the class for you, with the same checks as a class body. `inners` makes a composite; without
it a constant is made. `logic` and `decompose` are given as a lambda or as a function `(cls, …)`; the signature decides.

| Function | Description / Parameters |
|----------|--------------------------|
| `create_simple_object` | Makes a constant or a composite class, or its instance (`class_name`, `default`, `inners`, `value_type`, `validate`, `logic`, `decompose`, `return_instance=False`, `mixins=()`, `as_atom=False`, `mutable=True`). |
| `create_object_class` | Makes a composite class (`class_name`, `inners`, `logic`, `value_type`, `validate`, `decompose`). |

➡️ [README_OBJECT_AUTOMATE_CREATORS](https://github.com/simplibs/simplibs-object/blob/main/docs/README_OBJECT_AUTOMATE_CREATORS.md)

---

## 🧺 `bulk/` — Many classes at once

One function makes many classes from a list of cases, dictionaries, table rows, or a text in JSON, YAML or CSV;
the form of the source decides how it is read. A text can hold constants; a composite needs dictionaries or `BulkCase`.

| Name | Description / Parameters |
|------|--------------------------|
| `create_simple_object_bulk` | Makes the classes or instances that the source describes (`source`). |
| `BulkCase` | One definition of a bulk, with the arguments of `create_simple_object` (`class_name`, `default=UNSET`, `inners=UNSET`, …). |

➡️ [README_OBJECT_BULK](https://github.com/simplibs/simplibs-object/blob/main/docs/README_OBJECT_BULK.md)

---

## 🏷️ `protocols/` — Types for your signatures

The shapes of composite classes, instances and metadata, as `typing.Protocol` classes and short aliases, for annotations.
The protocols of `simplibs-base` and `simplibs-constant` are re-exported, so one import serves all three layers.

| Group | Names |
|-------|-------|
| Aliases (6) | `InnersMap`, `InnersTuple`, `NamesSet`, `NamesTuple`, `PathTuple`, `ValidTypes` |
| Classes (3) | `SimpleObjectProtocol`, `SimpleClassLike`, `SimpleClassType` |
| Metadata (2) | `SimpleObjectMetadataProtocol`, `SimpleMetadataLike` |
| Instances (7) | `InstanceBaseProtocol`, `AtomInstanceProtocol`, `CompositeInstanceProtocol`, `SimpleInstanceBaseProtocol`, `SimpleObjectInstanceProtocol`, `SimpleInstanceLike`, `SimpleInstanceType` |
| Methods (4) | `ClassMethodProtocol`, `LogicSignature`, `P`, `R` |

➡️ [README_OBJECT_PROTOCOLS](https://github.com/simplibs/simplibs-object/blob/main/docs/README_OBJECT_PROTOCOLS.md)

---

## 🧪 `testing/` — Test your own composites

One call, `assert_simple_object`, runs the whole set of checks that a composite should pass; each step is a named
pytest subtest. The kit needs `pytest` 9 or newer (`pip install "simplibs-object[testing]"`).

| Group | Names |
|-------|-------|
| Entry point (1) | `assert_simple_object` |
| Containers (3) | `InnerValue`, `ObjectCase`, `TestMixin` |
| Test data tools (2) | `random_data_filler`, `randomize_value` |
| Asserts (11) | `assert_calculate_value_method`, `assert_class_inheritance`, `assert_decompose_value_method`, `assert_reactivity_downward`, `assert_reactivity_upward`, and six of `simplibs-constant` |

➡️ [README_OBJECT_TESTING](https://github.com/simplibs/simplibs-object/blob/main/docs/testing/README_OBJECT_TESTING.md) ·
[ASSERTS](https://github.com/simplibs/simplibs-object/blob/main/docs/testing/README_OBJECT_TESTING_ASSERTS.md) ·
[CONTAINERS](https://github.com/simplibs/simplibs-object/blob/main/docs/testing/README_OBJECT_TESTING_CONTAINERS.md) ·
[TOOLS](https://github.com/simplibs/simplibs-object/blob/main/docs/testing/README_OBJECT_TESTING_TOOLS.md)

---

## ⚠️ Exceptions

The library defines no exception classes of its own. Every error is a structured
[`simplibs.exception`](https://pypi.org/project/simplibs-exception/) card, and the names start with `OBJECT_`. A card
that wraps a standard exception is also that exception, so `except ValueError` and `except TypeError` still catch it.
The errors of a single constant (`CONSTANT_…`) come from
[`simplibs-constant`](https://pypi.org/project/simplibs-constant/).

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
| `OBJECT_BULK_CSV_CALLABLE_NOT_SUPPORTED_ERROR` | `SimpleRuntimeError` | `ValueError` | A CSV cell of `validate`, `logic` or `decompose` is not empty. |
| `OBJECT_BULK_DATA_NOT_LIST_ERROR` | `SimpleRuntimeError` | `ValueError` | JSON or YAML decodes to something that is not a list. |
| `OBJECT_BULK_DECODE_FAILED_ERROR` | `SimpleRuntimeError` | `ValueError` | The text is not valid JSON or YAML. |
| `OBJECT_BULK_DICT_NOT_VALID_ERROR` | `SimpleRuntimeError` | `TypeError` | A dictionary has a key that `BulkCase` does not have as an argument, or has no `class_name`. |
| `OBJECT_BULK_INPUT_NOT_SEQUENCE_ERROR` | `SimpleRuntimeError` | `TypeError` | A runner for a sequence gets something that is not a list or tuple. |
| `OBJECT_BULK_INPUT_NOT_STR_ERROR` | `SimpleRuntimeError` | `TypeError` | A runner for CSV, JSON or YAML gets something that is not a string. |
| `OBJECT_BULK_ITEM_IS_NOT_BULK_DICT_ERROR` | `SimpleRuntimeError` | `TypeError` | An item of a list of cases is not a `BulkCase`. |
| `OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR` | `SimpleRuntimeError` | `TypeError` | An item of a list of dictionaries (also the items of a JSON or YAML list) is not a dictionary. |
| `OBJECT_BULK_TABLE_ROW_NOT_SEQUENCE_ERROR` | `SimpleRuntimeError` | `TypeError` | A row of a table is not a sequence. |
| `OBJECT_BULK_UNKNOWN_TYPE_NAME_ERROR` | `SimpleRuntimeError` | `ValueError` | A cell of `value_type` names no supported type. |
| `OBJECT_BULK_UNRECOGNIZED_ITEM_ERROR` | `SimpleRuntimeError` | `TypeError` | The first item of a sequence is not a `BulkCase`, a dict or a table row. |
| `OBJECT_BULK_UNSUPPORTED_SOURCE_ERROR` | `SimpleRuntimeError` | `TypeError` | `source` is neither a list or tuple nor a string. |
| `OBJECT_BULK_YAML_IMPORT_FAILED_ERROR` | `SimpleRuntimeError` | `ImportError` | YAML is read and `PyYAML` is not installed. |
| `OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR` | `SimpleRuntimeError` | `ValueError` | `calculate_value` gets an inner twice, by position and by name. |
| `OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR` | `SimpleRuntimeError` | `ValueError` | `calculate_value` gets more positional arguments than the class has inners. |
| `OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR` | `SimpleRuntimeError` | `ValueError` | `calculate_value` gets a keyword that is not the name of an inner. |
| `OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR` | `SimpleRuntimeError` | `TypeError` | A value is assigned to a composite without `_decompose`, or `decompose_value` is called on it. |
| `OBJECT_CREATOR_CALCULATE_DEFAULT_FAILED_ERROR` | `SimpleDefinitionError` | the original exception | `logic` raises while the creator runs it with the defaults of the inners to find the type of the value. |
| `OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR` | `SimpleDefinitionError` | `ValueError` | `inners` is `UNSET` or `None` for a composite. |
| `OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR` | `SimpleDefinitionError` | `ValueError` | `logic` is `UNSET` or `None` for a composite. |
| `OBJECT_CREATOR_COMPOSITE_HAS_NOT_DEFAULT_ERROR` | `SimpleDefinitionError` | `ValueError` | `create_simple_object` gets `default` together with `inners`. |
| `OBJECT_CREATOR_CONSTANT_HAS_NOT_DECOMPOSE_ERROR` | `SimpleDefinitionError` | `ValueError` | `decompose` is given without `inners`. |
| `OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR` | `SimpleDefinitionError` | `ValueError` | `logic` is given without `inners`. |
| `OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `decompose` is neither a callable that takes one value nor a function `(cls, value)`. |
| `OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR` | `SimpleDefinitionError` | `TypeError` | `inners` is not a tuple. |
| `OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR` | `SimpleDefinitionError` | `TypeError` | An item of `inners` is not a subclass of `SimpleConstant`. |
| `OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR` | `SimpleDefinitionError` | `NameError` | An inner would be a parameter of `logic` that the framework reserves or that is a Python keyword (`Cls`, `Class`, …). |
| `OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `logic` is neither a callable that takes one value per inner nor a function `(cls, …)` with the names of the inners. |
| `OBJECT_DECOMPOSE_ITEM_TYPE_ERROR` | `SimpleDefinitionError` | `TypeError` | When the class is written, an item that `_decompose` returns for the default is not of the type of its inner. |
| `OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR` | `SimpleDefinitionError` | `ValueError` | When the class is written, `_decompose` returns for the default a tuple whose length is not the number of inners. |
| `OBJECT_DECOMPOSE_RESULT_ERROR` | `SimpleRuntimeError` | `ValueError` | At run time, `_decompose` returns anything but a tuple with one item per inner. |
| `OBJECT_DEFAULT_DEFINED_IN_COMPOSITION_ERROR` | `SimpleDefinitionError` | `TypeError` | A composite class declares `_default`. |
| `OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR` | `SimpleDefinitionError` | `ValueError` | `_validate` returns `False` for the default that `_logic` calculates from the defaults of the inners. |
| `OBJECT_INNERS_EMPTY_ERROR` | `SimpleDefinitionError` | `ValueError` | `_inners` is an empty tuple. |
| `OBJECT_INNERS_INNER_IS_BASE_CLASS_ERROR` | `SimpleDefinitionError` | `TypeError` | An item of `_inners` is a base class (`SimpleConstant`, `SimpleObject`) and not a class you wrote. |
| `OBJECT_INNERS_INNER_NOT_CLASS_ERROR` | `SimpleDefinitionError` | `TypeError` | An item of `_inners` is not a class. |
| `OBJECT_INNERS_INNER_NOT_CONSTANT_SUBCLASS_ERROR` | `SimpleDefinitionError` | `TypeError` | An item of `_inners` does not inherit from `SimpleConstant`. |
| `OBJECT_INNERS_NAME_COLLISION_ERROR` | `SimpleDefinitionError` | `NameError` | Two inners produce the same attribute name. |
| `OBJECT_INNERS_NAME_RESERVED_ERROR` | `SimpleDefinitionError` | `NameError` | An inner would produce an attribute name that the framework reserves (`value`, `meta`, `owner`, …) or a Python keyword. |
| `OBJECT_INNERS_NOT_DEFINED_ERROR` | `SimpleDefinitionError` | `AttributeError` | The class does not declare `_inners`. |
| `OBJECT_INNERS_NOT_TUPLE_ERROR` | `SimpleDefinitionError` | `TypeError` | `_inners` is not a tuple. |
| `OBJECT_METHOD_NOT_DEFINED_ERROR` | `SimpleDefinitionError` | `AttributeError` | The class does not define `_logic`. |
| `OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR` | `SimpleRuntimeError` | `TypeError` | `random_data_filler` gets something that is not a simple instance. |
| `OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR` | `SimpleRuntimeError` | `RuntimeError` | No valid, distinct value was found in `retries` attempts. |
| `OBJECT_RANDOMIZE_REGISTRY_IS_RANDOMIZE_REGISTRY_BASE_ERROR` | `SimpleRuntimeError` | `TypeError` | `registry` is not a `simplibs-randomize` registry. |
| `OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR` | `SimpleRuntimeError` | `ValueError` | `retries` is zero or negative. |
| `OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR` | `SimpleRuntimeError` | `TypeError` | `retries` is not an `int`. |
| `OBJECT_RANDOMIZE_SKIP_IMMUTABLE_IS_BOOL_ERROR` | `SimpleRuntimeError` | `TypeError` | `skip_immutable` is not a `bool`. |
| `OBJECT_RANDOMIZE_SKIP_UNREGISTERED_IS_BOOL_ERROR` | `SimpleRuntimeError` | `TypeError` | `skip_unregistered` is not a `bool`. |
| `OBJECT_TESTING_INNER_VALUE_EMPTY_PATH_ERROR` | `SimpleRuntimeError` | `ValueError` | An `InnerValue` has an empty path. |
| `OBJECT_TESTING_INNER_VALUE_INVALID_PATH_TYPE_ERROR` | `SimpleRuntimeError` | `TypeError` | A segment of the path of an `InnerValue` is not a string. |

Each helper README ends with the errors of its own package.

---

## 🔗 Related libraries

* **[`simplibs-constant`](https://pypi.org/project/simplibs-constant/)** — the single constant: its type, its rule and its immutability. Every inner of a composite is one.
* **[`simplibs-base`](https://pypi.org/project/simplibs-base/)** — builds the classes and instances that composites are made of.
* **[`simplibs-exception`](https://pypi.org/project/simplibs-exception/)** — the error cards that every failure here is.
* **[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/)** — `UNSET`, the "not given" of the optional arguments.
* **[`simplibs-randomize`](https://pypi.org/project/simplibs-randomize/)** — the random values of the test data tools (the `testing` extra).

---

## ☯️ About simplibs

All libraries in the **simplibs** (Simple Libraries) ecosystem share a common
engineering philosophy:

* **Dyslexia-friendly:**
We actively minimize cognitive load. Code is atomized into small, self-contained units,
files are named directly after the logical task they perform, and explanations describe
*why* something is designed, not just *what* it is.
* **Programmer's Zen:**
Nothing should be missing, and nothing should be superfluous. We value clean execution
paths and robust, understandable code architectures over rushed, messy feature sets.
* **Defensive Style:**
We actively anticipate edge cases and failure modes so that only safe operational paths
remain. Our code is built to degrade gracefully rather than crash unexpectedly.
* **Minimalism:**
Find the most direct path to the goal in as few operational steps as possible without
taking shortcuts on safety, readability, or completeness.
* **Code as Craft:**
Code should be pleasant to look at, readable at a glance, and evoke structural harmony.
We treat software engineering as a precision trade.

---

### 🤝 Contributing & Community

This is an **open-source project** built with love and care. We strongly believe in
community collaboration and welcome any feedback, bug reports, or feature ideas!

* **Want to contribute?** Feel free to open an Issue or submit a Pull Request.
* **Want to get in touch?** If you'd like to discuss the project further, collaborate,
  or just say hello, feel free to open a GitHub Issue or start a Discussion.

---

### 📝 License

This library is released under the **MIT License**. Build great things!

---
