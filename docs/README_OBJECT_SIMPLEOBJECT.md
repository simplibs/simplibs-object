# 🏛️ `object/SimpleObject` — The Base of Composites

`SimpleObject` is the base class of every composite: a value that is **calculated from inner
constants** and, when you give it a way back, **split into them again**. You declare the inners and the
rule; the library builds instances whose inners are attributes and whose whole tree stays consistent
when any one of them changes. A composite is a `SimpleConstant`, so everything the constant layer
gives (type check, `_validate`, immutability) holds for it too.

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


area = Area()
area.value                    # -> 6
area.width = 5
area.value                    # -> 15
area.value = 30
(area.width, area.height)     # -> (10, 3)
```

The creators (`create_simple_object`, `create_object_class`) write this class for you from a few
arguments; see [`README_OBJECT_AUTOMATE_CREATORS`](README_OBJECT_AUTOMATE_CREATORS.md).

## A note on the blueprint and the instance

`Area` is a **blueprint**: it describes the composite and is never instantiated itself. `Area()` builds
an **instance** of a class that the library generates for the combination you ask for (mutable or
not, atom or composite). Every instance of the same combination shares one generated class, and
`area.meta` is the metadata of the blueprint.

```python
type(area).__name__           # -> 'AreaInstance'
area.meta is Area.meta        # -> True
```

## A note on the type and the missing `_default`

A class written by hand declares `_type`; the creators infer it from the value that `_logic`
calculates. A composite **never declares `_default`**: its default is what `_logic` returns for the
defaults of the inners. Declaring it is refused, because two sources for one number would disagree
sooner or later.

## A note on one tree

An instance is a tree. Assigning to an inner (`area.width = 5`) recalculates every composite above it.
Assigning to the composite (`area.value = 30`) calls `_decompose` and writes the parts into the inners.
Without `_decompose` a composite cannot be assigned a value, and says so (`is_decomposeable` is
`False`). In both directions the value is checked first, so a failed write changes nothing.

## A note on immutability

An immutable instance (`Area(mutable=False)`) refuses **every** assignment in its tree, the value and
the inners alike, with `CONSTANT_VALUE_LOCKED_ERROR`, the same card that an immutable constant gives.
The error is also an `AttributeError`, so a `try` that caught the bare one keeps working.

---

## 🧭 Table of Contents

* [`SimpleObject`](#simpleobject)
* [`Area()` — creating an instance](#area--creating-an-instance)
* [The values of an instance](#the-values-of-an-instance)
* [`calculate_value`](#calculate_value)
* [`decompose_value`](#decompose_value)
* [`meta`](#meta)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-the-simpleobject-class)

---

### `SimpleObject`

The class you subclass. The class body is checked when it is written: a mistake is an error at that
line, not a surprise at the first call.

**Attributes of a composite class:**

| Attribute | Needed | What it is |
|-----------|--------|------------|
| `_type` | yes | The type of the value: `int`, `int \| str`, `(int, str)`, … |
| `_inners` | yes | A non-empty tuple of classes (constants or composites), in the order of the parameters of `_logic`. |
| `_logic` | yes | A classmethod `(cls, …)` with one parameter per inner, that returns the value. |
| `_decompose` | no | A classmethod `(cls, value)` that returns a tuple with one item per inner. |
| `_validate` | no | The rule of the value, as in the constant layer. The default accepts everything. |
| `_default` | forbidden | Calculated from the inners; declaring it is an error. |

**Raises:**
* `SimpleDefinitionError` (`OBJECT_INNERS_NOT_DEFINED_ERROR`): `_inners` is missing.
* `SimpleDefinitionError` (`OBJECT_METHOD_NOT_DEFINED_ERROR`): `_logic` is missing.
* `SimpleDefinitionError` (`OBJECT_DEFAULT_DEFINED_IN_COMPOSITION_ERROR`): `_default` is declared.
* `SimpleDefinitionError` (`OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR`): `_validate` returns `False` for the default that `_logic` calculates.
* `SimpleDefinitionError` (`OBJECT_DECOMPOSE_LENGTH_MISMATCH_ERROR`, `OBJECT_DECOMPOSE_ITEM_TYPE_ERROR`): `_decompose` does not split the default into one item of the right type per inner.
* `SimpleDefinitionError` (`CONSTANT_METHOD_PARAMS_MISMATCH_ERROR`, `CONSTANT_METHOD_RETURN_TYPE_ERROR`): the parameters of a method do not match, or `_logic` returns a value of another type (cards of [`simplibs-constant`](https://pypi.org/project/simplibs-constant/)).
* The `OBJECT_INNERS_*` errors listed under [Errors of this package](#errors-of-this-package): `_inners` is not a tuple, is empty, holds a non-class, a base class or a name that collides.

**Example usage:**
```python
class Plain(SimpleObject):
    _type = int
    _inners = (Width, Height)

    @classmethod
    def _logic(cls, width, height):
        return width + height


Plain().value                 # -> 5
Plain.meta.is_decomposeable   # -> False
Plain().value = 7             # -> raises: no `_decompose`, so a value cannot be assigned

class Wrong(SimpleObject):
    _type = int
    _inners = (Width, Height)

    @classmethod
    def _logic(cls, w, h):
        return w * h
# -> raises: `_logic` has no parameters named like the inners
```

**Why the parameters are named like the inners.** The name of a parameter is the snake_case name of
its inner class (`Width` → `width`), so `_logic(cls, width, height)` reads like the formula and the
inner attributes of the instance carry the same names. A different name is an error, not a guess.

**Under the hood:**
```python
class SimpleObject(SimpleConstant):
    __metadata_process__ = SimpleObjectMetadata
    __core_class__ = True
    __instantiable__ = False

    _type: "ValidTypes" = UNSET
    _inners: "InnersTuple" = UNSET
```

💡 The declaration is run once when the class is written: `_logic` is called with the defaults of the
inners to get the default of the composite. A `_logic` that has a side effect has it at that moment.

[▲ Back to top](#-table-of-contents)

---

### `Area()` — creating an instance

Builds an instance of a composite blueprint. The call is the one of every simple class; the options
choose which generated class you get.

**Parameters:**
* `mixins` (*tuple*, keyword-only, default `()`): Mixins to apply to the instance.
* `as_atom` (*bool*, keyword-only, default `False`): `True` gives an instance that has only a value and no inner attributes.
* `mutable` (*bool*, keyword-only, default `True`): `False` gives an instance that refuses every assignment.

**Returns:**
* An instance whose value is the default of the composite and whose inners hold their defaults.

**Example usage:**
```python
Area().value                  # -> 6
Area(as_atom=True).value      # -> 6
hasattr(Area(as_atom=True), "width")   # -> False
Area(mutable=False).width     # -> 2
Area(mutable=False).value = 5 # -> raises: the instance is immutable
```

**Why an atom.** An atom is the composite seen from outside: one value, no tree, nothing to keep in
sync. It is cheaper and is what a layer above takes when it needs only the value.

[▲ Back to top](#-table-of-contents)

---

### The values of an instance

An instance of a composite has its own value and, for each inner, two attributes named by the inner:

| Attribute | Type | Description |
|-----------|------|-------------|
| `value` | the type of the composite | The calculated value. Assigning decomposes it into the inners (needs `_decompose`). |
| the name of an inner (`width`) | the type of the inner | The value of the inner. Assigning recalculates the composites above. |
| the name of an inner and `_instance` (`width_instance`) | an instance | The inner itself, for a deeper tree: `volume.area_instance.width`. |

**Raises:**
* `SimpleRuntimeError` (`CONSTANT_VALUE_NOT_OF_TYPE_ERROR` and the other cards of the constant layer): a value is of the wrong type or fails `_validate`.
* `SimpleRuntimeError` (`OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR`, also a `TypeError`): the value of a composite without `_decompose` is assigned.
* `SimpleRuntimeError` (`CONSTANT_VALUE_LOCKED_ERROR`, also an `AttributeError`): the instance is immutable.

**Example usage:**
```python
area = Area()
area.width_instance.value = 4
area.value                    # -> 12
area.value = "x"              # -> raises: the value is not an int
area.width = 2.5              # -> raises: the inner is not an int
```

[▲ Back to top](#-table-of-contents)

---

### `calculate_value`

Calculates what the value would be for the given values of the inners, without touching any instance.
Reach for it to test `_logic` or to compute a value you do not need an object for.

**Parameters:**
* `*args`: Values of the inners, in the order of `_inners`.
* `**kwargs`: Values of the inners, by name.

An omitted inner, or one given as `None`, takes its default.

**Returns:**
* The result of `_logic`.

**Raises:**
* `SimpleRuntimeError` (`OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR`, also a `ValueError`): more positional arguments than inners.
* `SimpleRuntimeError` (`OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR`, also a `ValueError`): an inner is given twice, by position and by name.
* `SimpleRuntimeError` (`OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR`, also a `ValueError`): a name that is not an inner.
* `SimpleRuntimeError` (`CONSTANT_VALUE_NOT_OF_TYPE_ERROR`): a value does not fit its inner.

**Example usage:**
```python
Area.calculate_value(4, 5)            # -> 20
Area.calculate_value(height=2)        # -> 4
Area.calculate_value(None, 4)         # -> 8
Area.calculate_value()                # -> 6
Area.calculate_value(4, 5, 6)         # -> raises: three values for two inners
Area.calculate_value(4, width=3)      # -> raises: width given twice
Area.calculate_value(depth=1)         # -> raises: no inner named depth
```

**Under the hood:**
```python
    # 1. Check the arguments and complete them with defaults
    params_dict = _process_calculate_value_params(cls, *args, **kwargs)

    # 2. Run `_logic` with the checked values
    outcome = cls.meta.logic(**params_dict)

    # 3. The result
    return outcome
```

[▲ Back to top](#-table-of-contents)

---

### `decompose_value`

Splits a value into the values of the inners, the way assigning `value` would. Reach for it to test
`_decompose`.

**Parameters:**
* `value` (*the type of the composite*): The value to split.

**Returns:**
* `tuple`: One item per inner, in the order of `_inners`.

**Raises:**
* `SimpleRuntimeError` (`OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR`, also a `TypeError`): the composite has no `_decompose`.
* `SimpleRuntimeError` (`CONSTANT_VALUE_NOT_OF_TYPE_ERROR`): the value is invalid.
* `SimpleRuntimeError` (`OBJECT_DECOMPOSE_RESULT_ERROR`, also a `ValueError`): `_decompose` returns anything but a tuple with one item per inner.

**Example usage:**
```python
Area.decompose_value(12)      # -> (4, 3)
Area.decompose_value("x")     # -> raises: the value is not an int
Plain.decompose_value(12)     # -> raises: Plain has no `_decompose`
```

**Under the hood:**
```python
    # 1. A composite that cannot decompose refuses
    if not cls.meta.is_decomposeable:
        raise_class_not_decomposeable(cls.meta)

    # 2. The value has to be valid
    cls.validate(value)

    # 3. Run `_decompose`
    outcome = cls.meta.decompose(value)

    # 4. One item per inner, in a tuple
    if not (isinstance(outcome, tuple) and len(outcome) == len(cls.meta.inners)):
        validate_decompose_result(cls, value, outcome)

    # 5. The result
    return outcome
```

[▲ Back to top](#-table-of-contents)

---

### `meta`

The metadata of the blueprint, calculated once when the class is written. It is what the rest of the
library (and your tests) read instead of looking at the class body again.

**Attributes** (those of a constant are listed in [`simplibs-constant`](https://pypi.org/project/simplibs-constant/)):

| Attribute | Type | Description |
|-----------|------|-------------|
| `class_name` | `str` | The name of the class. |
| `name_snake` | `str` | The name in snake_case; the name of the attribute when this class is an inner. |
| `value_type` | `type` | The type of the value. |
| `default` | any | The default, calculated from the defaults of the inners. |
| `inners` | `tuple` | The inner classes, in order. |
| `inners_map` | `dict` | The inner classes by name. |
| `inners_params_name` | `tuple[str, ...]` | The names of the inners, in the order of the parameters of `_logic`. |
| `logic` | callable | The verified `_logic`. |
| `decompose` | callable | The verified `_decompose`, or `UNSET`. |
| `is_decomposeable` | `bool` | A value can be assigned to the composite. |
| `names_unique` | `bool` | All node names in the tree are unique. |
| `composite_class_mutable`, `composite_class_immutable` | class | The generated bases of the instances. They are made on first use and kept. |

**Example usage:**
```python
Area.meta.inners_params_name  # -> ('width', 'height')
Area.meta.default             # -> 6
Area.meta.value_type          # -> int
Area.meta.is_decomposeable    # -> True
```

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
| `OBJECT_CALCULATE_DUPLICATE_ARGUMENT_ERROR` | `SimpleRuntimeError` | `ValueError` | `calculate_value` gets an inner twice, by position and by name. |
| `OBJECT_CALCULATE_TOO_MANY_ARGS_ERROR` | `SimpleRuntimeError` | `ValueError` | `calculate_value` gets more positional arguments than the class has inners. |
| `OBJECT_CALCULATE_UNKNOWN_PARAMETER_ERROR` | `SimpleRuntimeError` | `ValueError` | `calculate_value` gets a keyword that is not the name of an inner. |
| `OBJECT_COMPOSITE_NOT_DECOMPOSEABLE_ERROR` | `SimpleRuntimeError` | `TypeError` | A value is assigned to a composite without `_decompose`, or `decompose_value` is called on it. |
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

The errors of the creators are in [`README_OBJECT_AUTOMATE_CREATORS`](README_OBJECT_AUTOMATE_CREATORS.md#errors-of-this-package), those of bulk creation in [`README_OBJECT_BULK`](README_OBJECT_BULK.md#errors-of-this-package), those of the test kit in [`README_OBJECT_TESTING`](testing/README_OBJECT_TESTING.md#errors-of-this-package).

[⬅️ Back to main README](../README.md#-the-simpleobject-class)
