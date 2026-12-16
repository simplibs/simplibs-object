# 🧪 `object/testing` — A Test Kit for Composites

The test kit for classes written with `SimpleObject` or `SimpleConstant`. **One call**,
`assert_simple_object`, runs the whole set of checks that a composite should pass: that it is built
right, that a change of an inner reaches the whole and a change of the whole reaches the inners, that mutable
and immutable instances behave, and that mixins reach the instance. Each step is a named subtest, so a report says what broke.

```python
from simplibs.object import create_simple_object
from simplibs.object.testing import InnerValue, assert_simple_object

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_simple_object(
    "Area",
    inners=(Width, Height),
    logic=lambda width, height: width * height,
    decompose=lambda value: (value // 3, 3),
)


def test_area(subtests):
    assert_simple_object(
        subtests,
        Area,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 5),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    )
```

The kit needs the pytest `subtests` fixture (pytest 9 or newer, or the `pytest-subtests` plugin).

## Where everything is

| You want … | Read | Names |
|------------|------|-------|
| the whole set in one call | this page | `assert_simple_object` |
| one check, not all | [`README_OBJECT_TESTING_ASSERTS`](README_OBJECT_TESTING_ASSERTS.md) | `assert_calculate_value_method`, `assert_class_inheritance`, `assert_decompose_value_method`, `assert_reactivity_downward`, `assert_reactivity_upward`, and the six that come from `simplibs-constant` |
| a test as data, to reuse and loop | [`README_OBJECT_TESTING_CONTAINERS`](README_OBJECT_TESTING_CONTAINERS.md) | `InnerValue`, `ObjectCase`, `TestMixin` |
| random valid values | [`README_OBJECT_TESTING_TOOLS`](README_OBJECT_TESTING_TOOLS.md) | `random_data_filler`, `randomize_value` |

## A note on what you give and what runs

Each check that needs a **value of yours** is off until you give it one. The checks that need nothing
(inheritance, creating an instance) always run.

| You give | What runs |
|----------|-----------|
| nothing | the class derives from the right base; an instance is created |
| `test_value_change` | the value of the live instance changes |
| `test_reactivity_up` | a change of an inner reaches the composite |
| `test_reactivity_down` | a value of the composite reaches the inners |
| `test_mutability` | a mutable instance changes in place |
| `test_immutability` | an immutable instance refuses the value |
| `deep_check=True` (the default) | an instance made with a synthetic mixin; and the direct checks of `_validate`, `_logic` and `_decompose` **when the class itself defines them** |

## A note on the order and the first failure

The stages run in a fixed order: the shallow checks, then the parameter checks, then the deep ones. If the
instance cannot be created, nothing after it can run, so the call stops there and returns `None`; every
other failure is recorded and the rest goes on.

## A note on reuse

A list of `ObjectCase` objects (one per class, see the containers README) and one test that loops over
it keeps the checks of a whole package in one place.

---

## 🧭 Table of Contents

* [`assert_simple_object`](#assert_simple_object)
* [Quick reference — all 17](#quick-reference--all-17)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)

---

### `assert_simple_object`

The master runner. With `verbose=True` (the default) it does not raise for a failed check; it records the failure as a subtest.

**Parameters:**
* `subtests`: The pytest `subtests` fixture.
* `test_class` (*class*): The class under test.
* `mixins` (*tuple*, keyword-only, default `UNSET`): Mixins to apply to the instance that the shallow stage creates.
* `test_value_change` (*Any | InnerValue*, keyword-only, default `UNSET`): A value that the live instance has to accept, or an `InnerValue` for an inner.
* `test_reactivity_up` (*InnerValue*, keyword-only, default `UNSET`): The inner to change; the composite has to follow.
* `test_reactivity_down` (*Any*, keyword-only, default `UNSET`): A value of the composite; the inners have to follow.
* `test_mutability` (*Any*, keyword-only, default `UNSET`): A value for a mutable instance.
* `test_immutability` (*Any*, keyword-only, default `UNSET`): A value that an immutable instance has to refuse.
* `verbose` (*bool*, keyword-only, default `True`): Record every step as a subtest; `False` makes the first failed step raise.
* `intro` (*str*, keyword-only, default `""`): A prefix for the names of the subtests.
* `deep_check` (*bool*, keyword-only, default `True`): Run the deep stage.

**Returns:**
* The instance of the shallow stage, so the test can check more on it; `None` when no instance could be created.

**Fails when:** any of the checks it runs fails. Each one is described in
[the asserts](README_OBJECT_TESTING_ASSERTS.md); a failed step is named there as `test_…::step_name`.

**Example usage:**
```python
import pytest

from simplibs.object.testing import ObjectCase

CASES = [
    ObjectCase(
        test_class=Area,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 5),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    ),
    ObjectCase(test_class=Width, test_value_change=5, test_mutability=7, test_immutability=9),
]


@pytest.mark.parametrize("case", CASES, ids=lambda case: case.test_class.__name__)
def test_every_class(subtests, case):
    case.run_test(subtests, intro=f"{case.test_class.__name__}: ")


def test_the_instance_is_given_back(subtests):
    instance = assert_simple_object(subtests, Area)
    assert instance.value == 6
```

**Under the hood:**
```python
    # Verify inheritance from SimpleConstant / SimpleObject base
    assert_class_inheritance(
        subtests,
        test_class,
        verbose=verbose,
        intro=intro,
    )

    # Instantiate user target instance (with provided mixins or defaults)
    instance = assert_user_instance_creation(
        subtests,
        test_class,
        mixins=mixins,
        verbose=verbose,
        intro=intro,
    )

    # Guard clause: without an instance (verbose mode records the failure) no later stage can run
    if instance is None:
        return None
```

💡 The subtests of the value change have the same names in every stage that uses them, so only the first
stage that runs them records them step by step and the later ones fold them into their own step. That
keeps the report free of two subtests with one name.

[▲ Back to top](#-table-of-contents)

---

### Quick reference — all 17

| Group | Count | Names |
|-------|-------|-------|
| Entry point | 1 | `assert_simple_object` |
| Containers | 3 | `InnerValue`, `ObjectCase`, `TestMixin` |
| Tools | 2 | `random_data_filler`, `randomize_value` |
| Asserts of this package | 5 | `assert_calculate_value_method`, `assert_class_inheritance`, `assert_decompose_value_method`, `assert_reactivity_downward`, `assert_reactivity_upward` |
| Asserts of `simplibs-constant` | 6 | `assert_immutable_behavior`, `assert_instance_creation`, `assert_mutable_behavior`, `assert_user_instance_creation`, `assert_validate_method`, `assert_value_change` |

---

### Errors of this package

The kit raises cards only for the arguments of its tools and containers:
[`InnerValue`](README_OBJECT_TESTING_CONTAINERS.md#errors-of-this-package) and
[`random_data_filler`](README_OBJECT_TESTING_TOOLS.md#errors-of-this-package). A failed check is a pytest failure.

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)
