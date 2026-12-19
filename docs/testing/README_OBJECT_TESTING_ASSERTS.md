# ✅ `object/testing/asserts` — One Check, One Assert

Each assert checks **one thing** about a composite class or instance and records it as a named pytest
subtest, so a report says which step failed and not only that something did. Reach for a single assert
when `assert_simple_object` runs more than you want; use the master runner when you want the whole set.

```python
from simplibs.object import create_simple_object
from simplibs.object.testing import (
    InnerValue,
    assert_calculate_value_method,
    assert_class_inheritance,
    assert_decompose_value_method,
    assert_reactivity_downward,
    assert_reactivity_upward,
)

Width = create_simple_object("Width", default=2, value_type=int)
Height = create_simple_object("Height", default=3, value_type=int)
Area = create_simple_object(
    "Area",
    inners=(Width, Height),
    logic=lambda width, height: width * height,
    decompose=lambda value: (value // 3, 3),
)


def test_area_follows_its_inners(subtests):
    assert_calculate_value_method(subtests, Area)
    assert_reactivity_upward(subtests, Area(), new_value=InnerValue("width", 5))
```

The asserts need the pytest `subtests` fixture (pytest 9 or newer, or the `pytest-subtests` plugin).

## Which for what

| You want to check … | Assert | Of |
|---------------------|--------|----|
| the class derives from `SimpleConstant` or `SimpleObject` | `assert_class_inheritance` | this package |
| `calculate_value()` gives the default | `assert_calculate_value_method` | this package |
| `decompose_value(default)` gives the defaults of the inners | `assert_decompose_value_method` | this package |
| a change of an inner reaches the composite | `assert_reactivity_upward` | this package |
| a change of the composite reaches the inners | `assert_reactivity_downward` | this package |
| everything above and the rest, in one call | [`assert_simple_object`](README_OBJECT_TESTING.md#assert_simple_object) | this package |
| an instance can be created, and mixins reach it | `assert_instance_creation`, `assert_user_instance_creation` | `simplibs-constant` |
| the rule `_validate` accepts and refuses what it should | `assert_validate_method` | `simplibs-constant` |
| assigning a value changes the instance | `assert_value_change` | `simplibs-constant` |
| a mutable instance changes in place | `assert_mutable_behavior` | `simplibs-constant` |
| an immutable instance refuses every change | `assert_immutable_behavior` | `simplibs-constant` |

The six asserts of `simplibs-constant` are re-exported, so one import serves every test of a composite.
Their cards are in [`simplibs-constant`](https://pypi.org/project/simplibs-constant/); this README
describes the five that are written for composites.

## A note on how an assert reports

* **Every step is a subtest** with a fixed name, such as `test_reactivity_upward::composite_changed`. The
  name goes to the report, so a failure reads as *what broke*, and the steps that do not depend on it still run.
* **A step that cannot go on stops the assert.** If there is no inner to change, the assert records the
  failed step and returns; it does not pile up errors that all come from the same cause.
* **`verbose=False`** turns the subtests off: the first failed step raises at once, as a plain `assert`.
* **`intro`** is put before every subtest name, so one test can run an assert for several classes and tell
  them apart in the report (`intro="Area: "`).

---

## 🧭 Table of Contents

* [`assert_class_inheritance`](#assert_class_inheritance)
* [`assert_calculate_value_method`](#assert_calculate_value_method)
* [`assert_decompose_value_method`](#assert_decompose_value_method)
* [`assert_reactivity_upward`](#assert_reactivity_upward)
* [`assert_reactivity_downward`](#assert_reactivity_downward)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)

---

### `assert_class_inheritance`

Checks that a class is a simple class: a `SimpleObject` when it declares `_inners`, a `SimpleConstant`
otherwise.

**Parameters:**
* `subtests`: The pytest `subtests` fixture.
* `test_class` (*class*): The class under test.
* `verbose` (*bool*, default `True`): Record the step as a subtest.
* `intro` (*str*, default `""`): A prefix for the name of the subtest.

**Records:** `test_class_inheritance::test_inheritance_simple_object` for a class with `_inners`,
`…::test_inheritance_simple_constant` for one without.

**Fails when:** the class is not derived from the base that its `_inners` ask for.

**Example usage:**
```python
def test_area_is_a_composite(subtests):
    assert_class_inheritance(subtests, Area)
```

[▲ Back to top](#-table-of-contents)

---

### `assert_calculate_value_method`

Checks that `calculate_value` with the defaults of the inners gives the default of the composite.

**Parameters:** `subtests`, `test_class`, `verbose`, `intro` as above.

**Records:** `test_calculate_value::prepare_parameters`, `…::calculate_value`, `…::compare_with_default`.

**Fails when:** `_logic` raises for the defaults, or its result is not the default that the metadata holds.

**Example usage:**
```python
def test_area_calculates_its_default(subtests):
    assert_calculate_value_method(subtests, Area)
```

[▲ Back to top](#-table-of-contents)

---

### `assert_decompose_value_method`

Checks the round trip of the default: `decompose_value(default)` has to give back **the defaults of the
inners**. A class can pass its own checks (one item of the right type per inner) and still split a value
in a way that does not fit its `_logic`; this finds it.

**Parameters:** `subtests`, `test_class`, `verbose`, `intro` as above.

**Records:** `test_decompose_value::prepare_expected`, `…::decompose_value`, `…::compare_with_expected`.

**Fails when:** `_decompose` raises, or its tuple is not equal to the defaults of the inners (the message
shows both).

**Example usage:**
```python
def test_area_splits_its_default(subtests):
    assert_decompose_value_method(subtests, Area)
```

[▲ Back to top](#-table-of-contents)

---

### `assert_reactivity_upward`

Checks that a change of an inner reaches the composite: it sets the inner that the path names, then compares the
composite with what it was.

**Parameters:**
* `subtests`: The pytest `subtests` fixture.
* `instance` (*instance*): The composite instance to test; the path starts here.
* `new_value` (*InnerValue*): The inner and its new value. A plain value is refused, because there would be no inner to find.
* `verbose` (*bool*, default `True`): Record the steps as subtests.
* `verbose_value_change` (*bool*, default `True`): Record the steps of the value change inside it too.
* `intro` (*str*, default `""`): A prefix for the names.

**Records:** `test_reactivity_upward::capture_original_composite`, `…::validate_input_type`, `…::resolve_inner`,
`…::apply_inner_value` (with the steps of `assert_value_change` inside it), `…::composite_changed`.

**Fails when:**
* `new_value` is not an `InnerValue` (`validate_input_type`).
* The path leads to no inner (`resolve_inner`; the assert stops here).
* The new value equals the one the inner already has, or the inner refuses it (the steps of `assert_value_change`).
* The composite has the same value after the change: its `_logic` ignores that inner (`composite_changed`).

**Example usage:**
```python
def test_width_reaches_the_area(subtests):
    assert_reactivity_upward(subtests, Area(), new_value=InnerValue("width", 5))
```

[▲ Back to top](#-table-of-contents)

---

### `assert_reactivity_downward`

Checks that a value given to the composite reaches the inners: it sets the value, then compares every
inner with what `decompose_value` returns for it.

**Parameters:**
* `subtests`: The pytest `subtests` fixture.
* `instance` (*instance*): The composite instance to test.
* `new_value` (*Any*): The value to give to the composite.
* `verbose`, `verbose_value_change`, `intro`: As for `assert_reactivity_upward`.

**Records:** `test_reactivity_downward::is_composite`, `…::supports_decompose`, `…::apply_composite_value`
(with the steps of `assert_value_change` inside it), `…::compute_expected`, `…::compare_inners`.

**Fails when:**
* The instance is an atom or a constant: there are no inners (`is_composite`; the assert stops).
* The composite has no `_decompose` (`supports_decompose`; the assert stops).
* The value equals the current one or is refused.
* The composite does not hold the value that was written: its `_decompose` rounds, or is not the reverse of `_logic`
  (`assert_value_change::value_changed`, with the value that was read back, e.g. `expected 24, got 1`).
* An inner does not hold what `decompose_value` returns (`compare_inners`).

**Example usage:**
```python
def test_area_reaches_its_inners(subtests):
    assert_reactivity_downward(subtests, Area(), new_value=24)
```

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

The asserts raise no cards of their own: a failed step is a pytest failure with a message that names the
class and the path. The `InnerValue` they take raises the errors that are listed in
[`README_OBJECT_TESTING_CONTAINERS`](README_OBJECT_TESTING_CONTAINERS.md#errors-of-this-package).

[⬅️ Back to main README](../../README.md#-testing--test-your-own-composites)
