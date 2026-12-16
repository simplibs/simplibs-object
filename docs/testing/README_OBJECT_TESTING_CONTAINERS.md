# 📦 `object/testing/containers` — A Test Described as Data

The containers hold what a test of a composite needs to know: **which inner to change and to what**
(`InnerValue`), and **the whole description of one class to test** (`ObjectCase`). A test that is data can be
kept in a list, shared by several test files and run in a loop, instead of being written out again for
each class.

```python
from simplibs.object import create_simple_object
from simplibs.object.testing import InnerValue, ObjectCase

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_simple_object(
    "Area",
    inners=(Width, Height),
    logic=lambda width, height: width * height,
    decompose=lambda value: (value // 3, 3),
)
```

## Which for what

| You want to … | Use |
|---------------|-----|
| say *which inner* a test changes, and to what value | `InnerValue` |
| keep all the checks of one class in one reusable object | `ObjectCase` |
| a mixin that proves that mixins reach the instance | `TestMixin` (from [`simplibs-constant`](https://pypi.org/project/simplibs-constant/), re-exported) |

## A note on the path of an `InnerValue`

A path is a chain of **inner names**, written as `"area.width"` or as `("area", "width")`; both give the same
tuple. Each name is followed through the attribute `…_instance` of the instance (the name and `_instance`), so the path
`"area.width"` goes to `instance.area_instance.width_instance`. It names inners, never a value: the value
to set is the second argument.

---

## 🧭 Table of Contents

* [`InnerValue`](#innervalue)
* [`ObjectCase`](#objectcase)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)

---

### `InnerValue`

A frozen dataclass: a path to an inner and the value to set there. `assert_reactivity_upward` and the
`test_value_change` of `assert_simple_object` take it.

**Parameters:**
* `path` (*str | Iterable[str]*): The inner names, as `"a.b.c"` or `("a", "b", "c")`.
* `value` (*Any*): The value to set on the inner that the path leads to.

**Returns:**
* `InnerValue`: `.path` is always a tuple of strings, `.value` is the value.

**Raises:**
* `SimpleRuntimeError` (`OBJECT_TESTING_INNER_VALUE_EMPTY_PATH_ERROR`, also a `ValueError`): the path is empty.
* `SimpleRuntimeError` (`OBJECT_TESTING_INNER_VALUE_INVALID_PATH_TYPE_ERROR`, also a `TypeError`): a segment of the path is not a `str`.

**Example usage:**
```python
from simplibs.sentinels import UNSET

inner_value = InnerValue("area.width", 4)
inner_value.path              # -> ('area', 'width')
inner_value.value             # -> 4
InnerValue(("area", "width"), 4) == inner_value      # -> True
InnerValue("", 1)             # -> raises: the path is empty
InnerValue(("area", 1), 1)    # -> raises: a segment is not a str

area = Area()
InnerValue("width", 9).as_instance_tuple(area)[0] is area.width_instance      # -> True
InnerValue("width", 9).as_instance_tuple(area)[1]                             # -> 9
InnerValue("depth", 9).as_instance_tuple(area)                                # -> UNSET
```

**`as_instance_tuple(instance)`** follows the path from `instance` and returns
`(the inner instance, the value)`, or `UNSET` when a name on the way is not an inner. The tools that take
an `InnerValue` use it, and they report `UNSET` as a failed check with the path in the message.

**Under the hood:**
```python
        for part in self.path:
            inner_prop = f"{part}_instance"

            if not hasattr(current, inner_prop):
                return UNSET

            current = getattr(current, inner_prop)

            if current is None:
                return UNSET

        return current, self.value
```

[▲ Back to top](#-table-of-contents)

---

### `ObjectCase`

The checks of one class, kept as data. It mirrors the arguments of
[`assert_simple_object`](README_OBJECT_TESTING.md#assert_simple_object), so a case and a call are written the same way.

**Parameters** (all keyword-only):
* `test_class` (*class*): The composite class under test.
* `mixins` (*tuple*, default `UNSET`): Mixins to apply to the instances.
* `test_value_change` (*Any | InnerValue*, default `UNSET`): A value that has to be accepted, or an `InnerValue` for an inner.
* `test_reactivity_up` (*InnerValue*, default `UNSET`): A change of an inner that has to reach the composite.
* `test_reactivity_down` (*Any*, default `UNSET`): A value of the composite that has to reach the inners.
* `test_mutability` (*Any*, default `UNSET`): A value for the mutable instance.
* `test_immutability` (*Any*, default `UNSET`): A value that an immutable instance has to refuse.

A check with no value (`UNSET`) is not run.

**Returns:**
* `ObjectCase`; its method `run_test(subtests, *, verbose=True, intro="", deep_check=True)` runs `assert_simple_object` with these values and returns the created instance.

**Example usage:**
```python
case = ObjectCase(
    test_class=Area,
    test_value_change=12,
    test_reactivity_up=InnerValue("width", 5),
    test_reactivity_down=24,
    test_mutability=18,
    test_immutability=9,
)
case.test_class is Area       # -> True
ObjectCase(Area)              # -> raises: the arguments are keyword-only


def test_area(subtests):
    case.run_test(subtests)
```

**Under the hood:**
```python
        return assert_simple_object(
            subtests,
            self.test_class,
            mixins=self.mixins,
            test_value_change=self.test_value_change,
            test_reactivity_up=self.test_reactivity_up,
            test_reactivity_down=self.test_reactivity_down,
            test_mutability=self.test_mutability,
            test_immutability=self.test_immutability,
            verbose=verbose,
            intro=intro,
            deep_check=deep_check,
        )
```

💡 `ObjectCase` has slots and no `mixins` by default: a case with `mixins=UNSET` tests the class without any.

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
| `OBJECT_TESTING_INNER_VALUE_EMPTY_PATH_ERROR` | `SimpleRuntimeError` | `ValueError` | An `InnerValue` has an empty path. |
| `OBJECT_TESTING_INNER_VALUE_INVALID_PATH_TYPE_ERROR` | `SimpleRuntimeError` | `TypeError` | A segment of the path of an `InnerValue` is not a string. |

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)
