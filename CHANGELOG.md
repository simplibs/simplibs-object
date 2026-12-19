# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.0.0] - 2026-12-18

> The first stable release of the **composite layer**. It is released together with `simplibs-base` 1.0.0,
> `simplibs-constant` 1.0.0 and `simplibs-mixins` 1.0.0, and it needs the first two. The write of a composite
> is now **one step** that is planned and checked as a whole, so a tree can no longer be left half written.

### 💥 Breaking changes

* **`is_decomposeable` → `is_decomposable`**, and `raise_class_not_decomposeable` → `raise_class_not_decomposable`: the word is spelled in the usual way everywhere (the metadata, the tools, the docs). Code that read `meta.is_decomposeable` has to change the name
* **`_recalculate_self` and `_recalculate_inners` are gone.** A composite is written by the planned write of the constant layer, through `_compose` (its value from the inners as a write will leave them) and `_plan_down` (a value pushed down into the inners). `_compose` and `set_inners` are reserved names of a composite instead of the two old ones
* **The value-change hook is called for every node that changed** (the deepest first), with the declared class and the stored value, and not only for the node that was written. A write of the value that a node already holds changes nothing and reports nothing
* **A composite holds what its inners say.** A value that `_decompose` cannot split exactly is allowed: the composite keeps the value that `_logic` calculates from the parts, so `area.value = 31` can read back `30` (no error, see "A note on rounding" in the docs). `assert_reactivity_downward` reports a value that does not come back
* **The rule `_validate` of a composite** is applied to the calculated value of a write only when the class declares one; a class without a rule is checked for the type only
* **`calculate_value` applies the rule `_validate`** to its result, as the value of an instance would

### ✨ Added

* **`set_inners(**values)`** on mutable instances: writes several direct inners at once, so a rule that binds them together sees only the final state. It returns whether anything changed and refuses a name that is not a direct inner with `OBJECT_UNKNOWN_INNER_NAME_ERROR`
* **Copying**: `copy.copy` and `copy.deepcopy` give an independent tree with the values and the locks of the original, for both variants and the atom mode
* **`module=`** of `create_simple_object` and `create_object_class`: the `__module__` of the new class; by default the module of the caller
* **`SimpleObjectMembersProtocol`**: the part of the composite class that its instance shares, used by `SimpleObjectProtocol` and `CompositeInstanceProtocol`
* **`OBJECT_UNKNOWN_INNER_NAME_ERROR`** and **`OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR`** (`random_data_filler` with `skip_immutable=False` on an immutable or locked instance)
* **Thread safety**: the composite classes are made on first use under a lock, so two threads never make two classes for one blueprint
* **Reserved names** of a declarative class are checked when the class is written (`__blueprint_reserved_names__`, `__declarative_names__`); `init_mixins` and the names of `simplibs-base` are reserved for a composite as well, as they are for a constant

### 🔄 Changed

* **`CompositeInstanceProtocol` and `SimpleObjectInstanceProtocol`** are for static typing only; `isinstance` with them raises `TypeError`
* **`random_data_filler`**: the random value of a decomposable composite is a **best effort**. When it cannot be split into the inners (a locked inner, a lossy `_decompose`) the filler goes on with the inners instead of failing; a constant that cannot get a value is still an error. Immutable and locked instances raise the card above when `skip_immutable=False`
* **`randomize_value`**: `skip_unregistered` skips only a type without a randomizer; a randomizer that itself fails is raised. A registry that is empty (and so counts as false) is used, not replaced by the global one
* **Bulk creation**: a text whose first line is only `class_name` is read as a CSV with one column. The names in a CSV header are read without the spaces around them
* **Error cards**: the items of the context end with a full stop, as in the other libraries
* **`_plan_down` does not normalize the value again**: the rule of an inner runs once for a write, the rule of a composite twice (once before `_decompose` runs, once for the result) and not three times as before; `set_inners` no longer checks its values a second time
* **Dependencies**: `simplibs-constant>=1.0.0,<2`, `simplibs-base>=1.0.0,<2`, `simplibs-exception>=1.3.0`; the `testing` and `dev` extras need `simplibs-randomize>=1.0.0`
* **Development status**: Production/Stable

### 🐛 Fixed

* **The dry run of the rule** on the calculated default is made in the `return_bool` mode, as the rule is called everywhere else
* **Tests that "break" a composite** no longer patch generated classes (they are write-once); they use composites that are really wrong, made through the public API

### 📋 Improved

* **Documentation**: the examples use a composite whose `_decompose` is exact (hours and minutes); new notes on rounding and on the contract (the library checks values, the functions `_logic` and `_decompose` are trusted)
* **Tests**: 1364 tests with 100 % line and branch coverage; new tests for the planned write, copying, `set_inners`, `module=`, the lock, the reserved names and the test tools
* **Design notes** of every file match the code; **documentation** describes the write as one step, the hook, `set_inners`, copying, the protocols and the bulk detection of CSV, and its examples were run

---

## [0.2.0] - 2026-12-16

> `simplibs-object` is now the **composite layer** of the simplibs constants. The single constant, the metaclass
> machinery, the error classes, the settings and the mixins that this library used to carry itself moved to
> `simplibs-base`, `simplibs-constant` and `simplibs-mixins`; this library builds on the first two. Version 0.2.0
> is a preparation for 1.0.0, which will follow when all four libraries are released and checked together.

### 🗑️ Removed

Everything below now lives in the library that is named; `from simplibs.object import …` has to become an import from there.

* **Single constants and the class machinery** → `simplibs-constant` and `simplibs-base`: `SimpleBase`, `SimpleConstant`, `SimpleMeta`, `SimpleBaseMetadata`, `SimpleConstantMetadata`, `make_atom_class`, `create_instance`, and the instance protocols and value-property infrastructure for atoms
* **Mixins** → `simplibs-mixins`: `SimpleMixin`, all the built-in mixins (`Iterable`, `Mapping`, `Equality`, `Arithmetic`, `Snapshot`, `History`, `Permission`, `ImmutableMethods`, `ImmutableWithInners`, …) and the immutable update methods that return new instances
* **Error classes** → `simplibs-base`: `SimpleObjectError`, `SimpleDefinitionError`, `SimpleInitializationError`, `SimpleRuntimeError`. The common base for catching every library error is now `SimpleBaseError` of `simplibs-base`; this library defines no error classes of its own
* **Settings module**: the logging settings and the value-change callback → `simplibs.constant.settings` (see Changed)

### 🔄 Changed

* **Errors**: every failure is a structured card of `simplibs-exception`, raised as `SimpleDefinitionError`, `SimpleInitializationError` or `SimpleRuntimeError` of `simplibs-base`. This library has 51 error names, all starting with `OBJECT_`; those of a single constant (`CONSTANT_…`) come from `simplibs-constant`. A card that wraps a standard exception is also that exception, so `except ValueError`, `except TypeError` and `except AttributeError` keep working
* **Immutable instances** refuse **every** assignment in their tree, the value and the inners alike, with `CONSTANT_VALUE_LOCKED_ERROR` (also an `AttributeError`). The value property of an immutable instance now has a setter whose only job is this error, as in the constant layer
* **`logic` and `decompose` of the creators** are accepted in the short form (any callable that takes one positional argument per inner, resp. the value: a lambda, a named function, a `functools.partial`, a built-in) or in the full form `(cls, …)`. The **signature** decides, never the name or the kind of the callable. A callable with neither form ends in `OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR` / `OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR`
* **Value-change hook** is the one of `simplibs-constant` (`simplibs.constant.settings.on_value_change`). A composite reports the **declared class** and the **stored** value (after `normalize`), and only when the value really changed
* **Hashable defaults**: the default of a composite is checked for hashing by `simplibs-constant` when the class is first used, for mutable and immutable instances alike; a `list` or `dict` default is refused
* **Reserved names**: an inner may not be named `Cls` (it would be the parameter `cls` twice); `_type` and `_default` are reserved by the atom, so the composite adds only `_inners`, `_logic` and `_decompose`
* **Testing**: the asserts of `simplibs-constant` (`assert_instance_creation`, `assert_user_instance_creation`, `assert_validate_method`, `assert_value_change`, `assert_mutable_behavior`, `assert_immutable_behavior`) and `TestMixin` are re-exported, not carried here. `assert_reactivity_upward` finds the inner instance of an `InnerValue` itself and records a new subtest `resolve_inner`; a path that leads nowhere is a failed check
* **Test data tools**: `random_data_filler` and `randomize_value` need `simplibs-randomize`, which is no longer an optional extra of the whole library but belongs to the `testing` extra
* **Dependencies**: `simplibs-constant>=0.1.0`, `simplibs-base>=0.1.0`, `simplibs-exception>=1.2.0` (was `1.0.2`), `simplibs-sentinels>=1.0.0`

### ✨ Added

* **Python 3.14**: the classifiers, the CI matrix and the test suite cover 3.11, 3.12, 3.13 and 3.14
* **Extras**: `testing` (`pytest>=9.0`, `simplibs-randomize>=0.1.1`), `yaml` (`pyyaml>=6.0`) and `dev`; the test kit gives a clear dependency card when the `testing` extra is missing
* **New error cards**: `OBJECT_CREATOR_LOGIC_NOT_VALID_ERROR`, `OBJECT_CREATOR_DECOMPOSE_NOT_VALID_ERROR`, `OBJECT_BULK_ITEM_IS_NOT_DICT_ERROR`, `OBJECT_BULK_DICT_NOT_VALID_ERROR`
* **`InnerValue` in `test_value_change`** of `assert_simple_object` and `ObjectCase`: the change is tested on the inner instance that the path points at
* **`py.typed`** is declared in `package-data`, so it is part of the built wheel
* **Documentation**: a new main `README.md` (quick start in four levels, structure, error table, related libraries) and detailed references in `docs/`: `README_OBJECT_SIMPLEOBJECT`, `README_OBJECT_AUTOMATE_CREATORS`, `README_OBJECT_BULK`, `README_OBJECT_PROTOCOLS`, and `testing/` with `README_OBJECT_TESTING`, `…_ASSERTS`, `…_CONTAINERS` and `…_TOOLS`

### 🐛 Fixed

* **Bulk creation from JSON and YAML**: an item that was not an object (`[1]`, `- 5`), a misspelt key or a missing `class_name` ended in a bare `TypeError` from the dataclass. Each is now a card that names the position of the item (the cards are also a `TypeError`)
* **Bulk creation from CSV**: a missing or empty `mutable` column made every instance immutable, while a `BulkCase` is mutable by default. A missing column or an empty cell now keeps the default of the field (`mutable=True`, `return_instance=False`, `as_atom=False`)
* **`OBJECT_DECOMPOSE_ITEM_TYPE_ERROR` on Python 3.14**: the type of an inner written as a union (`int | float`) was named `Union`; the card now takes the name from the metadata (`int | float`)
* **`logic` wrapper of the creator**: an inner whose name was also the name used to call the rule hid it and ended in a misleading "the calculation failed" card instead of the card for the reserved name
* **`assert_simple_object`**: when `test_reactivity_up` and `test_mutability` were given without `test_reactivity_down`, both recorded the steps of the value change under the same subtest names. Each stage that runs now spends the flag, so no two subtests share a name

### 📋 Improved

* **Tests**: 1295 tests with 100 % line and branch coverage (enforced by `fail_under` in `pyproject.toml`), checked on Python 3.11 to 3.14, and with targeted mutation checks of the changed code
* **CI**: `.github/workflows/tests.yml` runs the suite with coverage on Linux, Windows and macOS with Python 3.11 to 3.14; the README carries the `tests` badge
* **Packaging**: `pyproject.toml` follows the template of the guide (keywords, classifiers, urls, `readme`, coverage and pytest settings)

---

## [0.1.2] - 2026-11-18

### 🐛 Fixed

* **`assert_immutable_behavior` could pass while proving nothing.** Any exception counted as
  "assignment rejected", so a `new_value` that the class would reject anyway (invalid) or that equals
  the current value made the check green. A new subtest `new_value_is_acceptable` first requires the
  value to be valid for the class and different from the current one, as `assert_value_change` does for
  the mutable case. **Behavior change** of the testing helper: a test passing such a value now fails.
* **`assert_reactivity_downward` compared with `zip`**, which stops at the shorter side: a
  `decompose_value` returning too few (or too many) values left the remaining inner components unchecked
  and the test green. The two lengths are compared first.
* **`verbose_value_change` cascade in `assert_simple_object`** used `or`, which turned detailed reporting
  back on after an earlier stage had already reported the value change. It now uses `and`, as the
  documentation always described: detailed only while no earlier stage reported it.
* **`assert_value_change`**: `InnerValue.as_instance_tuple` returns the bare `UNSET` (not a pair) when
  the path cannot be resolved; unpacking it failed with a confusing `TypeError`. The result is checked
  first, so a wrong path is reported as "could not be resolved".
* **`assert_user_instance_creation`** could end on an unbound name when the creation failed in verbose
  mode. It now returns `None` in that case, and `assert_simple_object` stops there instead of going on
  with `None`.
* **`assert_class_inheritance`**: passing something that is not a class raised `TypeError` from
  `issubclass`; it is now a failed check with a message.

### 🔄 Changed

* **Failure messages**: the plain `assert` statements of the testing package now say what was expected
  (pytest does not rewrite the asserts of an installed package, so they failed with an empty text).

### 📋 Improved

* **Tests**: new tests for the acceptable-value check and the non-class guard.
* **Documentation**: corrected design notes (`TestMixin` is not used by the method-level assertions;
  "directly or indirectly" for the inheritance contract).

---

## [0.1.1] - 2026-09-07

### 🐛 Fixed

* **Root Exception `skip_locations` Field**:
Renamed `_skip_locations` to `skip_locations` in `SimpleObjectError` to align with the constructor contract of `simplibs-exception`. This ensures internal library stack frames are correctly filtered out from tracebacks, pointing diagnostics directly to user code.

### 📋 Improved

* **IDE Autocompletion DX**:
Removed explicit `cls: "Simple...Protocol"` type annotations from user-facing declarative hook signatures (`_validate` on `SimpleConstant`; `_logic`, `_decompose`, and `_validate` on `SimpleObject`). This prevents IDEs like PyCharm from injecting protocol imports into subclasses when auto-generating method stubs.
* **Core Dependency Update**:
Upgraded `simplibs-exception` to `1.0.2` to resolve type checker warnings (`PyTypeChecker`) when using context-managed test helpers.

---

## [0.1.0] - 2026-08-24

### ✨ Added

#### Core

* `SimpleBase` — common architectural foundation for the `simplibs-object` hierarchy
* `SimpleConstant` — declarative definition of atomic, typed values with defaults, validation, and normalization
* `SimpleObject` — declarative composition of multiple inner objects into a derived value
* Support for `_type`, `_default`, `_inners`, `_logic`, `_decompose`, and `_validate` declarations
* Automatic default-value derivation for composite objects from their inner defaults and `_logic`

#### Declarative Object System

* Declarative class definitions serving as stable blueprints for runtime instances
* Automatic generation of the object interface from the class definition
* Standardized validation and normalization API
* Value creation and decomposition through `_logic` and `_decompose`
* Value update support for existing instances
* Write-once protection for processed class definitions

#### Metadata & Metaclass

* `SimpleMeta` — metaclass responsible for processing and validating `SimpleBase`, `SimpleConstant`, and `SimpleObject` definitions
* `SimpleBaseMetadata` — metadata layer for common class information
* `SimpleConstantMetadata` — metadata processing for atomic definitions
* `SimpleObjectMetadata` — metadata processing for composite definitions
* Method processing and signature verification for `_validate`, `_logic`, and `_decompose`
* Definition-time validation of types, defaults, inners, methods, and their relationships
* Early detection of invalid class definitions during class creation

#### Runtime Instances

* Dynamic creation of specialized atomic and composite runtime classes
* `make_atom_class` — runtime class creation for atomic objects
* `make_composite_class` — runtime class creation for composite objects
* `create_instance` — centralized runtime instance construction
* Support for mutable and immutable instance variants
* `__slots__`-based lightweight instance storage
* Runtime properties for accessing inner objects
* Instance protocols for common runtime behavior
* Value-property infrastructure for controlled value access and updates

#### Reactive Composition

* Automatic recalculation of composite values when inner values change
* Upward propagation of changes from inner objects toward the composition root
* Downward propagation through `_decompose` when a composite value is changed
* Recursive propagation through nested composite structures
* Owner relationships between inner objects and their containing objects
* Deterministic dependency flow based directly on the declared composition

#### Immutability

* Immutable instance support through `mutable=False`
* Immutable instances without value setters
* Immutable update methods returning new, consistent instances
* `ImmutableMethods` mixin for immutable value updates
* `ImmutableWithInners` mixin for convenient immutable updates of inner objects

#### Mixins

* `SimpleMixin` — base contract for reusable instance capabilities
* Dynamic mixin injection without requiring traditional multiple inheritance
* Core mixins for shared instance infrastructure
* Collection mixins for iterable, mapping, and collection behavior
* Comparison mixins for equality, ordering, and hashing
* Generic and interface mixins
* Lifecycle, copying, and pickle support
* Numeric and operator mixins
* Representation and formatting mixins
* Immutable update mixins
* State management mixins including defaults, dirty tracking, history, and permissions
* Property and metadata convenience mixins
* Support for creating custom mixins independently of domain-specific object definitions

#### Built-in Mixins

* `NodesTuple`
* `NodesDicts`
* `Snapshot`
* `Infrastructure`
* `Serialization`
* `CollectionBase`
* `Iterable`
* `Mapping`
* `Collection`
* `Equality`
* `Ordering`
* `ClassGetItem`
* `Call`
* `ContextManager`
* `Copyable`
* `PickleState`
* `PicleReduce`
* `Lifecycle`
* `Arithmetic`
* `Unary`
* `Bitwise`
* `Inplace`
* `Conversion`
* `ValueDisplay`
* `ValueFormatting`
* `ImmutableMethods`
* `ImmutableWithInners`
* `Volume`
* `Equalizer`
* `InnersProperty`
* `MetaShortcuts`
* `DefaultState`
* `DirtyTracking`
* `History`
* `Permission`

#### Tools

* `automate_creators` — programmatic creation of constant and object blueprints
* `bulk` — bulk creation of blueprints and instances from structured input
* `randomize` — integration with [`simplibs-randomize`](https://github.com/simplibs/simplibs-randomize) for generating valid random values
* `testing` — reusable assertions and test helpers for `SimpleObject` and `SimpleMixin` definitions
* Support for testing complete object structures and mixin configurations

#### Exceptions

* `SimpleObjectError` — common base exception for all library errors
* `SimpleDefinitionError` — errors in class and blueprint definitions
* `SimpleInitializationError` — errors during instance creation
* `SimpleRuntimeError` — errors occurring during runtime value manipulation
* Integration with [`simplibs-exception`](https://github.com/simplibs/simplibs-exception) for structured exception output
* Internal traceback filtering so diagnostics focus on the relevant user code
* Support for catching all library errors through `SimpleObjectError` or individual error categories

#### Settings

* Configurable library logging without automatic root logger configuration
* Optional value-change callback through the logging settings module
* Explicit opt-in behavior for logging configuration

#### Documentation

* Complete documentation for core classes
* Dedicated documentation for metadata processing
* Documentation for runtime instance creation
* Documentation for instance protocols and value properties
* Complete mixin overview and individual mixin documentation
* Documentation for `automate_creators`, `bulk`, and `randomize`
* Dedicated testing documentation
* Quick-start examples for basic objects, validation, mutability, composition, and mixins
* Main project README introducing the architecture and intended usage

#### Quality Assurance

* Test suite covering core object definitions and runtime behavior
* Tests for metadata processing and class validation
* Tests for atomic and composite instance creation
* Tests for mutable and immutable behavior
* Tests for reactive value propagation
* Tests for mixin compatibility and behavior
* Tests for exception handling and error propagation
* Testing utilities for validating user-defined objects and mixins

#### Dependencies

* `simplibs-exception` — structured exception framework underlying `SimpleObjectError`
* `simplibs-randomize` — optional random value generation and test-data support

---

## Legend

* 🔄 **Changed** — modifications to existing functionality
* ✨ **Added** — new features and components
* 🐛 **Fixed** — bug fixes
* 📋 **Improved** — enhancements to existing features
* ⚠️ **Deprecated** — deprecated functionality
* 🗑️ **Removed** — removed functionality
* 💥 **Breaking changes** — changes that need a change in the code that uses the library
