# 🎲 `object/testing/tools` — Random Test Data

Two tools that fill instances with **random values that the class accepts**, for tests that should not
depend on the numbers that the author happened to pick. They draw the values with
[`simplibs-randomize`](https://pypi.org/project/simplibs-randomize/) from the declared type of each node
and assign them through the real setters, so a value that the class refuses is never kept.

```python
from simplibs.object import create_simple_object
from simplibs.object.testing import random_data_filler, randomize_value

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
| fill a whole instance, inners and all | `random_data_filler` |
| give one instance a new random value | `randomize_value` |

## A note on what the filler touches

`random_data_filler` goes through the tree. A **constant** gets a random value. A **composite that can
decompose** is offered a random value too, as a **best effort**: such a value often cannot be split into
the inners (a locked inner, a `_decompose` that loses a remainder), and the write refuses it, so after
`retries` attempts the filler goes on without it. Then every inner is filled in turn, so the value of the
composite ends as `_logic` of the inners and the whole tree is consistent. A composite without
`_decompose` is not assigned directly, only its inners are filled. A constant that cannot get a value is an error.

## A note on what a new value has to be

A value is kept only when it is **different** from the current one and the setter **accepts** it. A
candidate that fails either test is thrown away and another is drawn, up to `retries` times; then the tool
stops with an error and does not leave the instance half filled with a value it refused.

## A note on immutable instances

An immutable instance refuses every assignment, so by default (`skip_immutable=True`) the filler leaves it
as it is, and so it does a locked one. With `skip_immutable=False` it tries, every attempt fails, and the
result is the error for an exhausted search.

---

## 🧭 Table of Contents

* [`random_data_filler`](#random_data_filler)
* [`randomize_value`](#randomize_value)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)

---

### `random_data_filler`

Fills an instance and everything below it with random valid values.

**Parameters:**
* `instance` (*instance*): The root of the tree to fill.
* `retries` (*int*, keyword-only, default `5`): How many candidates to try for each node. Positive.
* `registry` (*RegistryBase | None*, keyword-only, default `None`): A registry of `simplibs-randomize` with your own randomizers; `None` takes the global one.
* `skip_unregistered` (*bool*, keyword-only, default `False`): `True` leaves a node whose type has no randomizer as it is; `False` raises.
* `skip_immutable` (*bool*, keyword-only, default `True`): `True` leaves an immutable or locked instance as it is.
* `validate` (*bool*, keyword-only, default `True`): Check the arguments. The tool turns it off for its own recursive calls.

**Returns:**
* The same `instance`, changed in place.

**Raises:**
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR`): `instance` is not an instance of a simple class.
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR`, `OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR`): `retries` is not a positive `int`.
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_REGISTRY_IS_RANDOMIZE_REGISTRY_BASE_ERROR`): `registry` is not a registry of `simplibs-randomize`.
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_SKIP_UNREGISTERED_IS_BOOL_ERROR`, `OBJECT_RANDOMIZE_SKIP_IMMUTABLE_IS_BOOL_ERROR`): a switch is not a `bool`.
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR`, also a `RuntimeError`): no valid, distinct value in `retries` attempts.
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR`, also a `ValueError`): `skip_immutable` is `False` and an instance is immutable or locked.
* `RandomizeError` (`RANDOMIZE_RESOLVE_NOT_FOUND_ERROR`): the type of a node has no randomizer and `skip_unregistered` is `False`.
* `RandomizeError` (`RANDOMIZE_RESOLVE_EXECUTION_FAILED_ERROR`): a randomizer itself fails; `skip_unregistered` does not hide that.

**Example usage:**
```python
area = Area()
random_data_filler(area) is area                  # -> True
area.value == area.width * area.height            # -> True
(area.width, area.height) != (2, 3)               # -> True

frozen = Area(mutable=False)
random_data_filler(frozen)                        # skips an immutable instance
(frozen.width, frozen.height)                     # -> (2, 3)
random_data_filler(frozen, skip_immutable=False)  # -> raises: the instance refuses every value
random_data_filler(5)                             # -> raises: not an instance of a simple class
random_data_filler(area, retries=0)               # -> raises: retries must be positive
```

**Under the hood:**
```python
    if skip_immutable and (is_immutable or is_locked):
        return instance

    # ------------------------------------------------------------
    # 3. Leaf Constant & Decomposable Composite Direct Randomization
    # ------------------------------------------------------------
    if instance.meta.is_constant:
        randomize_value(instance, retries=retries, registry=registry, skip_unregistered=skip_unregistered, validate=False)
    elif instance.meta.is_decomposable:
        # 3.1 Best effort: the inners are filled in step 4 anyway
        try:
            randomize_value(instance, retries=retries, registry=registry, skip_unregistered=skip_unregistered, validate=False)
        except SimpleRuntimeError as error:
            if error.error_name != "OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR":
                raise

    # ------------------------------------------------------------
    # 4. Recursive Composite Children Traversal
    # ------------------------------------------------------------
    if hasattr(instance.meta, "inners"):
        for inner in instance.meta.inners:
```

💡 The fill is **random**, so a test that uses it checks a **property** that holds for any valid values
(`area.value == area.width * area.height`), never a fixed number.

[▲ Back to top](#-table-of-contents)

---

### `randomize_value`

Gives **one** instance a new random value; it does not look at the inners.

**Parameters:**
* `instance` (*instance*): The instance to change.
* `retries` (*int*, keyword-only, **required**): How many candidates to try.
* `registry` (*RegistryBase | None*, keyword-only, **required**): The registry of randomizers; `None` takes the global one.
* `skip_unregistered` (*bool*, keyword-only, default `False`): As above.
* `validate` (*bool*, keyword-only, default `True`): Check the arguments.

**Returns:**
* The same `instance`, changed in place.

**Raises:**
* The errors of the arguments and `RANDOMIZE_RESOLVE_NOT_FOUND_ERROR`, as for `random_data_filler`.
* `SimpleRuntimeError` (`OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR`): no valid, distinct value in `retries` attempts.

**Example usage:**
```python
width = Width()
randomize_value(width, retries=5, registry=None) is width     # -> True
isinstance(width.value, int)                                  # -> True
randomize_value(width, retries=0, registry=None)              # -> raises: retries must be positive
```

**Under the hood:**
```python
    for _ in range(retries):

        # 3.1 Generate candidate value matching type hint
        try:
            value_type = instance.meta.value_type
            new_value = value_randomizer(value_type)
        except RandomizeError as error:
            # Only a missing randomizer is skipped; a failing one is a bug worth seeing
            if skip_unregistered and error.error_name == "RANDOMIZE_RESOLVE_NOT_FOUND_ERROR":
                return instance
            raise

        # 3.2 Ensure candidate value differs from current state
        if new_value == instance.value:
            continue

        # 3.3 Attempt state mutation via property setter
        # noinspection PyBroadException
        try:
            instance.value = new_value
            return instance

        # 3.4 Catch setter validation failures and retry
        except Exception:
            continue
```

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
| `OBJECT_RANDOMIZE_INSTANCE_IS_SIMPLE_CONSTANT_BASE_ERROR` | `SimpleRuntimeError` | `TypeError` | `random_data_filler` gets something that is not a simple instance. |
| `OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR` | `SimpleRuntimeError` | `ValueError` | `random_data_filler` is told not to skip immutable instances (`skip_immutable=False`) and gets an immutable or locked one. |
| `OBJECT_RANDOMIZE_RANDOM_DATA_FILLER_EXHAUSTED_ERROR` | `SimpleRuntimeError` | `RuntimeError` | No valid, distinct value was found in `retries` attempts. |
| `OBJECT_RANDOMIZE_REGISTRY_IS_RANDOMIZE_REGISTRY_BASE_ERROR` | `SimpleRuntimeError` | `TypeError` | `registry` is not a `simplibs-randomize` registry. |
| `OBJECT_RANDOMIZE_RETRIES_IS_GREATER_THAN_ZERO_ERROR` | `SimpleRuntimeError` | `ValueError` | `retries` is zero or negative. |
| `OBJECT_RANDOMIZE_RETRIES_IS_INT_ERROR` | `SimpleRuntimeError` | `TypeError` | `retries` is not an `int`. |
| `OBJECT_RANDOMIZE_SKIP_IMMUTABLE_IS_BOOL_ERROR` | `SimpleRuntimeError` | `TypeError` | `skip_immutable` is not a `bool`. |
| `OBJECT_RANDOMIZE_SKIP_UNREGISTERED_IS_BOOL_ERROR` | `SimpleRuntimeError` | `TypeError` | `skip_unregistered` is not a `bool`. |

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)
