import importlib
from pathlib import Path

import pytest

PACKAGE_NAME = "object"

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")

# The public names, written out by hand and grouped by what they are. Adding or removing one is a decision.
EXPECTED: set[str] = {
    # The base class of a composite
    "SimpleObject",
    # The creators
    "create_simple_object",
    "create_object_class",
    "create_simple_object_bulk",
    # The case of a bulk creation
    "BulkCase",
}

# The sub-packages of the root: besides the public names the package shows only these. `SimpleObjectMetadata` is the module of
# a file of the root (it is a name of the package because `SimpleObject` imports it); the folders that start with `_` are private.
SUBPACKAGES: set[str] = {
    "automate_creators",
    "metadata",
    "property_builders",
    "protocols",
    "shared_api",
    "testing",
    "SimpleObjectMetadata",
}

CALLABLES: tuple[str, ...] = ("create_simple_object", "create_object_class", "create_simple_object_bulk")
CLASSES: tuple[str, ...] = ("SimpleObject", "BulkCase")

# The sub-packages that have an `__all__` of their own, written out by hand.
DOMAINS: dict[str, set[str]] = {
    "protocols": {
        # Protocols of a composite class, of its instance and of its metadata
        "SimpleObjectProtocol",
        "SimpleObjectMembersProtocol",
        "CompositeInstanceProtocol",
        "SimpleObjectInstanceProtocol",
        "SimpleObjectMetadataProtocol",
        # Aliases for annotations
        "SimpleClassLike",
        "SimpleClassType",
        "SimpleInstanceLike",
        "SimpleInstanceType",
        "SimpleMetadataLike",
        # The signature of the logic
        "LogicSignature",
        "P",
        "R",
        # Taken over from the layers below
        "AtomInstanceProtocol",
        "ClassMethodProtocol",
        "InstanceBaseProtocol",
        "SimpleInstanceBaseProtocol",
        "NamesSet",
        "NamesTuple",
        "PathTuple",
        "ValidTypes",
        # Aliases of containers
        "InnersMap",
        "InnersTuple",
    },
    "testing": {
        "assert_simple_object",
        "assert_calculate_value_method",
        "assert_class_inheritance",
        "assert_decompose_value_method",
        "assert_immutable_behavior",
        "assert_instance_creation",
        "assert_mutable_behavior",
        "assert_reactivity_downward",
        "assert_reactivity_upward",
        "assert_user_instance_creation",
        "assert_validate_method",
        "assert_value_change",
        "InnerValue",
        "ObjectCase",
        "TestMixin",
        "random_data_filler",
        "randomize_value",
    },
    "shared_api": {"create_properties_for_inner"},
}

# The names of the root that are the very objects of a sub-package: the name and the sub-package it comes from.
ORIGINS: dict[str, str] = {
    "create_simple_object": "automate_creators",
    "create_object_class": "automate_creators",
    "create_simple_object_bulk": "automate_creators",
    "BulkCase": "automate_creators",
}

# Names that live in a layer below or in a sub-package and must NOT be in the root.
ABSENT_FROM_ROOT: set[str] = {
    "SimpleConstant",
    "create_constant_class",
    "SimpleObjectMetadata",
    "InnerValue",
    "ObjectCase",
    "assert_simple_object",
    "create_properties_for_inner",
    "COMPOSITE_RESERVED_NAMES",
    "INNER_FORBIDDEN_NAMES",
}


def test_the_public_names_are_exactly_the_agreed_ones() -> None:
    assert set(package.__all__) == EXPECTED


def test_no_name_is_listed_twice() -> None:
    assert len(package.__all__) == len(set(package.__all__))


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_every_public_name_exists(name: str) -> None:
    assert hasattr(package, name)


def test_a_star_import_brings_exactly_the_public_names() -> None:
    namespace: dict = {}
    exec(f"from simplibs.{PACKAGE_NAME} import *", namespace)
    namespace.pop("__builtins__")
    assert set(namespace) == EXPECTED


def test_nothing_else_is_public() -> None:
    # Besides the public names, the package shows only its own sub-packages.
    public = {name for name in dir(package) if not name.startswith("_")}
    assert public - set(package.__all__) <= SUBPACKAGES


@pytest.mark.parametrize("name", CALLABLES)
def test_the_functions_are_callable(name: str) -> None:
    assert callable(getattr(package, name))


@pytest.mark.parametrize("name", CLASSES)
def test_the_classes_are_classes(name: str) -> None:
    assert isinstance(getattr(package, name), type)


@pytest.mark.parametrize("domain", sorted(DOMAINS))
def test_a_sub_package_lists_exactly_its_agreed_names(domain: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{domain}")
    assert set(module.__all__) == DOMAINS[domain]
    assert len(module.__all__) == len(set(module.__all__))
    assert all(hasattr(module, name) for name in module.__all__)


@pytest.mark.parametrize(("name", "origin"), sorted(ORIGINS.items()))
def test_a_root_name_is_the_very_object_of_its_sub_package(name: str, origin: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{origin}")
    assert getattr(package, name) is getattr(module, name), name


def test_the_package_is_marked_as_typed() -> None:
    assert (Path(package.__file__).parent / "py.typed").is_file()


@pytest.mark.parametrize("name", sorted(ABSENT_FROM_ROOT))
def test_a_name_that_belongs_elsewhere_is_not_in_the_root(name: str) -> None:
    assert name not in package.__all__


def test_the_shared_api_hands_out_the_very_function_of_the_property_builders() -> None:
    shared_api = importlib.import_module(f"simplibs.{PACKAGE_NAME}.shared_api")
    property_builders = importlib.import_module(f"simplibs.{PACKAGE_NAME}.property_builders")

    assert shared_api.create_properties_for_inner is property_builders.create_properties_for_inner


def test_the_testing_kit_hands_out_the_test_mixin_of_the_constant_layer() -> None:
    from simplibs.constant.testing import TestMixin

    assert importlib.import_module(f"simplibs.{PACKAGE_NAME}.testing").TestMixin is TestMixin
