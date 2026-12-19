from functools import partial
from threading import RLock
from typing import TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.base import InstanceProfile
from simplibs.constant import SimpleConstantMetadata
from simplibs.constant.shared_api import process_type, process_classmethod
# Inners
from .metadata.init_processors.default import raise_default_is_defined_in_composition
from .metadata.init_processors.inners import process_inners, compute_names_unique
from .metadata.init_processors.methods import (
    verify_classmethod_for_object,
    verify_decompose_outcome,
)
from .metadata.composite_class import make_composite_class
from ._validations import validate_composite_default_is_accepted_by_rule
# Annotations
if TYPE_CHECKING:
    from .protocols import SimpleObjectMetadataProtocol, CompositeInstanceProtocol


# Reentrant: a composite class is made from the classes of its inners, which may be composites
_COMPOSITE_CLASS_LOCK = RLock()


class SimpleObjectMetadata(SimpleConstantMetadata):
    """The metadata of a composite class: the fields of a constant plus the inners and the methods.

    Extends the constant's metadata. The composite classes are made on first use and then kept.
    """

    __slots__ = (
        "inners",
        "logic",
        "decompose",
        "inners_params_name",
        "inners_map",
        "is_decomposable",
        "names_unique",
        "_composite_class_mutable",
        "_composite_class_immutable",
    )

    def _process_user_data(self: "SimpleObjectMetadataProtocol") -> None:
        """Read and check `_type`, `_inners`, `_logic`, `_decompose` and `_validate` of the class."""

        # 1. A composite is not a constant
        self.is_constant = False

        # 2. A composite computes its default, so it may not declare one
        if "_default" in self.owner_class.__dict__:
            raise_default_is_defined_in_composition(self.owner_class)

        # 3. The type of the value
        self.value_type, self.value_type_name = process_type(self.owner_class)

        # 4. The inners, the uniqueness of the names in the tree, and the lookups by name
        self.inners = process_inners(owner_class=self.owner_class)
        self.names_unique, tree_names = compute_names_unique(self.name_snake, self.inners)
        self.node_names_set.update(tree_names)
        self.inners_map = {inner.meta.name_snake: inner for inner in self.inners}
        self.inners_params_name = tuple(inner.meta.name_snake for inner in self.inners)

        # 5. What the inners say about the parameters of `_logic`
        inners_default = tuple(inner.meta.default for inner in self.inners)

        # 6. `_logic`, verified and run once with the defaults; its result is the default
        self.logic, self.default = process_classmethod(
            method_name="_logic",
            expected_params=("cls", *self.inners_params_name),
            expected_args_params_count=1 + len(self.inners_params_name),
            expected_args_defaults=inners_default,
            expected_kwargs_defaults={},
            expected_return_type=self.value_type,
            owner_class=self.owner_class,
            return_calculated_value=True,
            classmethod_verifier=verify_classmethod_for_object,
        )

        # 7. `_decompose`, verified against the inners
        self.decompose = process_classmethod(
            method_name="_decompose",
            expected_params=("cls", "value"),
            expected_args_params_count=2,
            expected_args_defaults=(self.default,),
            expected_kwargs_defaults={},
            expected_return_type=tuple,
            owner_class=self.owner_class,
            classmethod_verifier=verify_classmethod_for_object,
            outcome_verifier=verify_decompose_outcome,
        )

        # 8. A value can be assigned only when this class and all inner composites can decompose
        self.is_decomposable = (
            self.decompose is not UNSET
            and all(
                inner.meta.is_constant or inner.meta.is_decomposable
                for inner in self.inners
            )
        )

        # 9. `_validate`, as in a constant; it has to accept the calculated default
        self.validate = process_classmethod(
            method_name="_validate",
            expected_params=("cls", "value", "return_bool"),
            expected_args_params_count=2,
            expected_args_defaults=(),
            expected_kwargs_defaults={"return_bool": False},
            expected_return_type=bool | None,
            test_value=(self.default,),
            test_kwargs={"return_bool": True},
            owner_class=self.owner_class,
            outcome_verifier=partial(
                validate_composite_default_is_accepted_by_rule,
                default_value=self.default,
            ),
        )

        # 10. The instance base classes are made on first use
        self._atom_class_mutable = UNSET
        self._atom_class_immutable = UNSET
        self._composite_class_mutable = UNSET
        self._composite_class_immutable = UNSET

    def build_profile(
        self: "SimpleObjectMetadataProtocol",
        as_atom: bool,
        mutable: bool,
    ) -> InstanceProfile:
        """Build the profile of an instance of this composite.

        Args:
            as_atom: Build an atom (no inner instances) instead of a composite.
            mutable: The instance may change.

        Returns:
            The profile of the instance.
        """

        # 1. The profile; an atom has one node, so its names are unique
        return InstanceProfile(
            is_atom=as_atom,
            mutable=mutable,
            default=self.default,
            names_unique=True if as_atom else self.names_unique,
        )

    def instance_base_class(
        self: "SimpleObjectMetadataProtocol",
        profile: InstanceProfile,
    ) -> "CompositeInstanceProtocol":
        """Choose the atom or the composite base class by the profile."""
        if profile.is_atom:
            return self.atom_class_mutable if profile.mutable else self.atom_class_immutable
        return self.composite_class_mutable if profile.mutable else self.composite_class_immutable

    @property
    def composite_class_mutable(self: "SimpleObjectMetadataProtocol") -> "CompositeInstanceProtocol":
        """The composite base class of mutable instances; made on first use."""
        if self._composite_class_mutable is UNSET:
            with _COMPOSITE_CLASS_LOCK:
                if self._composite_class_mutable is UNSET:
                    self._composite_class_mutable = make_composite_class(self.owner_class.__metadata__)
        return self._composite_class_mutable

    @property
    def composite_class_immutable(self: "SimpleObjectMetadataProtocol") -> "CompositeInstanceProtocol":
        """The composite base class of immutable instances; made on first use."""
        if self._composite_class_immutable is UNSET:
            with _COMPOSITE_CLASS_LOCK:
                if self._composite_class_immutable is UNSET:
                    self._composite_class_immutable = make_composite_class(
                        self.owner_class.__metadata__,
                        mutable=False,
                    )
        return self._composite_class_immutable


_DESIGN_NOTES = """
# SimpleObjectMetadata — What a Composite Class Knows

## Purpose
Adds the inners, `_logic` and `_decompose` to the metadata of a constant and chooses the instance base
class: the atom (a composite called with `as_atom=True`) or the composite.

## State

| Field | Holds |
| :---- | :---- |
| `inners` | The inner classes, in order |
| `inners_map`, `inners_params_name` | The inners by name, and the names in order |
| `logic`, `decompose` | The verified classmethods; `decompose` is `UNSET` when not defined |
| `is_decomposable` | A value can be assigned to the composite |
| `names_unique` | All node names in the tree are unique |
| `_composite_class_mutable`, `_composite_class_immutable` | The cached composite classes |

## Order of `_process_user_data`
`_logic` is verified before `_decompose`, because its dry run gives the default of the composite, which
`_decompose` is then checked with. `_validate` comes last, since its dry run uses that default as well.

## The Default of a Composite
A composite has no `_default`: it is the result of running `_logic` with the defaults of the inners.

## Atom Variant
A composite created with `as_atom=True` has no inner instances and one node, so `names_unique` is
`True` for it.

## Lazy Composite Classes
Like the atom classes of the constant layer, they are made on first access and kept.

## The Hashable Default
The metadata does not check it. The constant layer checks the default for hashing once, when the atom
class is first made, for mutable and immutable instances alike, and a composite class stands on that atom
class. A composite whose value is a mutable type (`list`, `dict`) cannot be instantiated, because the
default would be one object shared by every instance and by the class.
"""
