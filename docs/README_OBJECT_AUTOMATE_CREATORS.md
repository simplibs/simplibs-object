# 🏭 `object/automate_creators` — Make Classes From Arguments

The creators write a constant or composite class for you from a few arguments, so a rule that fits on
one line does not need a class body. A class made by a creator is the same class you would have written
by hand ([`SimpleObject`](README_OBJECT_SIMPLEOBJECT.md)), with the same checks.

```python
from simplibs.object import create_simple_object, create_object_class

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_object_class("Area", (Width, Height), lambda width, height: width * height)

Area().value                  # -> 6
```

## Which for what

| You want to … | Use |
|---------------|-----|
| make a constant **or** a composite with one function | `create_simple_object` |
| make a composite and get the clearest error when a part is missing | `create_object_class` |
| make many classes from a list, a table, JSON, YAML or CSV | [`create_simple_object_bulk`](README_OBJECT_BULK.md) |
| make a constant class only | `create_constant_class` of [`simplibs-constant`](https://pypi.org/project/simplibs-constant/) |

`create_simple_object` decides by `inners`: without it a constant is made, with it a composite, and an
argument that belongs to the other kind is an error, not silently ignored.

## A note on the two forms of `logic` and `decompose`

Each can be written in the short form that a lambda has, or in the full form of a class method. The
**signature** decides, never the name or the kind of the callable:

| You pass | It is | What happens |
|----------|-------|--------------|
| `lambda width, height: …`, or a function `(a, b)` with one positional parameter per inner | short form | It is wrapped; the parameters take the names of the inners. |
| `functools.partial(…)`, `operator.mul`, a bound method, an object with `__call__` | short form | The same. Anything that takes exactly that many positional arguments works. |
| a function `(cls, width, height)`: `cls` first, one parameter more than the inners | full form | It is used as it is; the names have to match the inners. |
| anything else: too few or too many parameters, a keyword-only parameter without a default, a number, `None` | — | `OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR` (`…_DECOMPOSE_…` for `decompose`). |

For `decompose` the short form takes the value (`lambda value: …`) and the full form is `(cls, value)`.
A function whose first parameter is called `cls` and that takes one parameter more than the short form
is the full form, even when it would also fit the short one (`(cls, a, b=3)` for two inners).

*Why by signature:* a lambda and a named function with the same parameters are the same rule, and a
callable that is not a function (a `partial`, a built-in) has no code to look at but has a signature.

## A note on the type of the value

Without `value_type` the creator **runs `logic` once** with the defaults of the inners and takes the type
of the result. A `logic` that fails then is an error of its own
(`OBJECT_CREATOR_CALCULATE_DEFAULT_FAILED_ERROR`) and carries the original exception. With `value_type`
the type is taken as given and the class is checked when it is written.

## A note on the names of the inners

The parameters of `logic` are the snake_case names of the inners (`Width` → `width`). An inner whose
name cannot be a parameter (`Cls`, a Python keyword such as `Class` or `From`) or whose attribute the
framework reserves (`Value`, `Meta`, `Logic`) is refused, with the name of the inner and what to rename.

---

## 🧭 Table of Contents

* [`create_simple_object`](#create_simple_object)
* [`create_object_class`](#create_object_class)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-automate_creators--make-classes-from-arguments)

---

### `create_simple_object`

The one-call creator: a constant or a composite, as a class or, with `return_instance=True`, as an
instance.

**Parameters:**
* `class_name` (*str*): The name of the class.
* `default` (*Any*, default `UNSET`): The value of a constant. A composite takes none.
* `inners` (*tuple of classes*, default `UNSET`): The inner classes. Giving it makes a composite.
* `value_type` (*type*, default `UNSET`): The type of the value; inferred when omitted.
* `validate` (*Callable*, default `UNSET`): The rule of the value: a callable with one positional argument that returns a `bool`, or the full `(cls, value, *, return_bool)`.
* `logic` (*Callable*, default `UNSET`): The rule that calculates the value from the inners. Needed for a composite, refused for a constant.
* `decompose` (*Callable*, default `UNSET`): The way back, from the value to the inners. Refused for a constant.
* `return_instance` (*bool*, default `False`): `True` returns an instance instead of the class.
* `mixins` (*tuple*, default `()`): Mixins of the instance; used only with `return_instance=True`.
* `as_atom` (*bool*, default `False`): The instance has no inners; used only with `return_instance=True`.
* `mutable` (*bool*, default `True`): `False` makes an instance that refuses every assignment; used only with `return_instance=True`.
* `module` (*str | None*, default `None`): The `__module__` of the new class, which pickling, `repr` and tools show; `None` takes the module of the code that called the creator.

**Returns:**
* The new class, or its instance when `return_instance=True`.

**Raises:**
* `SimpleDefinitionError` (`OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR`, `OBJECT_CREATOR_CONSTANT_HAS_NOT_DECOMPOSE_ERROR`): a constant gets `logic` or `decompose`.
* `SimpleDefinitionError` (`OBJECT_CREATOR_COMPOSITE_HAS_NOT_DEFAULT_ERROR`): a composite gets `default`.
* Everything that `create_object_class` and `create_constant_class` raise.

**Example usage:**
```python
Count = create_simple_object("Count", default=4)                   # a constant; the type is int
Count.meta.value_type                                              # -> int
Rect = create_simple_object("Rect", inners=(Width, Height), logic=lambda width, height: width * height)
Rect().value                                                       # -> 6
create_simple_object("Fixed", inners=(Width, Height), logic=lambda width, height: width * height, return_instance=True, mutable=False).value
# -> 6
create_simple_object("Bad", default=1, inners=(Width,), logic=lambda width: width)   # -> raises: a composite takes no default
create_simple_object("Bad", default=1, logic=lambda value: value)                    # -> raises: a constant takes no logic
```

**Under the hood:**
```python
    # 1. Route to SimpleConstant creation for leaf nodes
    if inners is UNSET:
        # 1.1 A constant has neither `logic` nor `decompose`
        validate_constant_has_not_logic(class_name, logic)
        validate_constant_has_not_decompose(class_name, decompose)
    # 2. Route to SimpleObject creation for composite nodes
    else:
        # 2.1 A composite calculates its default, so it takes none
        validate_composite_has_not_default(class_name, default)
    # 3. Return class blueprint or instantiated object
    return (
        _class
        if not return_instance
        else _class(
            mixins=mixins,
            as_atom=as_atom,
            mutable=mutable
        )
    )
```

[▲ Back to top](#-table-of-contents)

---

### `create_object_class`

Makes a composite class. Use it when you know you want a composite: a missing `inners` or `logic` is
reported as such.

**Parameters:**
* `class_name` (*str*): The name of the class.
* `inners` (*tuple of classes*): The inner classes, in the order of the parameters of `logic`.
* `logic` (*Callable*): The rule that calculates the value, in the short or the full form ([the note](#a-note-on-the-two-forms-of-logic-and-decompose)).
* `value_type` (*type*, default `UNSET`): The type of the value; inferred from the default result of `logic` when omitted.
* `validate` (*Callable*, default `UNSET`): The rule of the value.
* `decompose` (*Callable*, default `UNSET`): The way back; without it the composite cannot be assigned a value.
* `module` (*str | None*, default `None`): The `__module__` of the new class; `None` takes the module of the code that called the creator.

**Returns:**
* `type`: The new composite class, a subclass of `SimpleObject`.

**Raises:**
* `SimpleDefinitionError` (`OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR`, `OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR`): `inners` or `logic` is `UNSET` or `None`.
* `SimpleDefinitionError` (`OBJECT_CREATOR_INNERS_IS_NOT_TUPLE_ERROR`, `OBJECT_CREATOR_INNER_IS_NOT_SIMPLE_CONSTANT_SUBCLASS_ERROR`, `OBJECT_CREATOR_INNER_NAME_RESERVED_ERROR`): `inners` is not a tuple of simple classes with usable names.
* `SimpleDefinitionError` (`OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR`, `OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR`): the callable has neither form.
* `SimpleDefinitionError` (`OBJECT_CREATOR_CALCULATE_DEFAULT_FAILED_ERROR`): `logic` raises for the defaults of the inners.
* `SimpleDefinitionError` (`CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`): `validate` has neither form (a card of `simplibs-constant`).
* Every error of [`SimpleObject`](README_OBJECT_SIMPLEOBJECT.md#errors-of-this-package), because the class is written at the end.

**Example usage:**
```python
Box = create_object_class(
    "Box",
    (Width, Height),
    lambda width, height: width + height,
    validate=lambda value: value > 0,
    decompose=lambda value: (value - 1, 1),
)
box = Box()
box.value = 10
(box.width, box.height)       # -> (9, 1)
box.value = 0                 # -> raises: the rule rejects the value

def logic(cls, width, height):
    return width * height

create_object_class("Full", (Width, Height), logic)().value          # -> 6
create_object_class("Part", (Width, Height), lambda width: width)    # -> raises: one parameter for two inners
create_object_class("Many", [Width, Height], lambda width, height: width)   # -> raises: inners is not a tuple
create_object_class("Odd", (Width, "Height"), lambda width, height: width)  # -> raises: an inner is not a class
```

**Under the hood:**
```python
    # 2. Extract inner parameter names and defaults
    _params = load_parameters_from_inners(class_name, inners)

    # 3. Normalize logic signature
    _logic = process_logic(logic, _params.keys(), class_name)

    # 4. Infer output value_type if omitted
    if value_type is UNSET:
        _default_value = calculate_default(_logic, tuple(_params.values()))
        value_type = type(_default_value)

    # 5. Prepare class namespace blueprint
    namespace = {
        "_inners": inners,
        "_type": value_type,
        "_logic": classmethod(_logic),
    }

    # 8. Dynamically instantiate subclass and return
    new_class = type(class_name, (SimpleObject,), namespace)

    return new_class
```

💡 `logic` runs when the class is made, to find the type (only without `value_type`), and once more when
the class is written, to find the default. Keep it free of side effects.

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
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

A class that the creator has made is written like any other, so its errors are those of
[`SimpleObject`](README_OBJECT_SIMPLEOBJECT.md#errors-of-this-package) and of
[`simplibs-constant`](https://pypi.org/project/simplibs-constant/).

[⬅️ Back to main README](../README.md#-automate_creators--make-classes-from-arguments)
