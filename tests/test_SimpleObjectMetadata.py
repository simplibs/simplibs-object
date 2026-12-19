import pytest

from simplibs.base.exceptions import SimpleDefinitionError, SimpleInitializationError
from simplibs.constant import SimpleConstantMetadata
from simplibs.object import SimpleObject, create_simple_object
from simplibs.object.SimpleObjectMetadata import SimpleObjectMetadata
from simplibs.sentinels import UNSET


def define(source: str, **scope):
    namespace = {"SimpleObject": SimpleObject, **scope}
    exec(source, namespace)
    return namespace["Made"]


@pytest.fixture
def wide_class(width_class, depth_class):
    """A composite `Wide` of `Width` and `Depth`: the same width appears below `Outer` twice."""
    return create_simple_object("Wide", inners=(width_class, depth_class), value_type=int, logic=lambda width, depth: width * depth)


@pytest.fixture
def outer_class(area_class, wide_class):
    """A composite `Outer` whose tree repeats the name `width`."""
    return create_simple_object("Outer", inners=(area_class, wide_class), value_type=int, logic=lambda area, wide: area * wide)


def test_it_extends_the_metadata_of_a_constant() -> None:
    assert issubclass(SimpleObjectMetadata, SimpleConstantMetadata)


def test_the_metadata_of_a_class_is_made_by_it(area_class) -> None:
    assert type(area_class.meta) is SimpleObjectMetadata


def test_a_composite_is_not_a_constant(area_class) -> None:
    assert area_class.meta.is_constant is False


def test_it_knows_the_inners_and_their_names(area_class, width_class, height_class) -> None:
    meta = area_class.meta

    assert meta.inners == (width_class, height_class)
    assert meta.inners_params_name == ("width", "height")
    assert meta.inners_map == {"width": width_class, "height": height_class}
    assert list(meta.inners_map) == ["width", "height"]


def test_it_knows_the_type_of_the_value(area_class) -> None:
    assert area_class.meta.value_type is int
    assert area_class.meta.value_type_name == "int"


def test_the_default_is_the_logic_run_with_the_defaults_of_the_inners(area_class, volume_class) -> None:
    assert area_class.meta.default == 6
    assert volume_class.meta.default == 12


def test_the_logic_is_kept_as_it_was_verified(area_class) -> None:
    assert area_class.meta.logic(width=4, height=5) == 20


def test_the_names_of_the_tree_include_the_composite_and_every_inner(volume_class) -> None:
    assert volume_class.meta.node_names_set == {"volume", "area", "width", "height", "depth"}


def test_the_names_of_a_tree_are_unique_when_they_do_not_repeat(volume_class) -> None:
    assert volume_class.meta.names_unique is True


def test_the_names_of_a_tree_are_not_unique_when_one_repeats(outer_class) -> None:
    assert outer_class.meta.names_unique is False


def test_a_composite_that_decomposes_is_decomposable(area_class) -> None:
    assert area_class.meta.is_decomposable is True
    assert area_class.meta.decompose(15) == (5, 3)


def test_a_composite_whose_inner_composites_decompose_is_decomposable(volume_class) -> None:
    assert volume_class.meta.is_decomposable is True


def test_a_composite_without_decompose_is_not_decomposable(plain_class) -> None:
    assert plain_class.meta.decompose is UNSET
    assert plain_class.meta.is_decomposable is False


def test_an_inner_composite_that_cannot_decompose_makes_the_whole_not_decomposable(plain_class, depth_class) -> None:
    outer = create_simple_object(
        "Outer",
        inners=(plain_class, depth_class),
        value_type=int,
        logic=lambda plain, depth: plain * depth,
        decompose=lambda value: (value // 2, 2),
    )

    assert outer.meta.decompose is not UNSET
    assert outer.meta.is_decomposable is False


def test_an_atom_inner_does_not_need_to_decompose(area_class) -> None:
    assert area_class.meta.inners[0].meta.is_constant is True
    assert area_class.meta.is_decomposable is True


def test_a_class_written_as_a_class_is_processed_in_the_same_way(width_class, height_class) -> None:
    made = define(
        """
class Made(SimpleObject):
    _inners = (W, H)
    _type = int

    @classmethod
    def _logic(cls, width, height):
        return width * height

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value > 0
""",
        W=width_class,
        H=height_class,
    )

    assert (made.meta.default, made.meta.inners_params_name, made.meta.is_decomposable) == (6, ("width", "height"), False)


def test_a_declared_default_is_refused(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        define(
            """
class Made(SimpleObject):
    _inners = (W, H)
    _type = int
    _default = 5

    @classmethod
    def _logic(cls, width, height):
        return width * height
""",
            W=width_class,
            H=height_class,
        )

    assert caught.value.error_name == "OBJECT_DEFAULT_DEFINED_IN_COMPOSITION_ERROR"


def test_a_missing_type_is_refused(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        define(
            """
class Made(SimpleObject):
    _inners = (W, H)

    @classmethod
    def _logic(cls, width, height):
        return width * height
""",
            W=width_class,
            H=height_class,
        )

    assert caught.value.error_name == "CONSTANT_TYPE_NOT_DEFINED_ERROR"


def test_a_logic_that_returns_another_type_is_refused(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        define(
            """
class Made(SimpleObject):
    _inners = (W, H)
    _type = int

    @classmethod
    def _logic(cls, width, height):
        return "text"
""",
            W=width_class,
            H=height_class,
        )

    assert caught.value.error_name == "CONSTANT_METHOD_RETURN_TYPE_ERROR"


def test_a_rule_that_rejects_the_calculated_default_is_refused(width_class, height_class) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        create_simple_object(
            "Rejecting",
            inners=(width_class, height_class),
            value_type=int,
            logic=lambda width, height: width * height,
            validate=lambda value: value > 100,
        )

    assert caught.value.error_name == "OBJECT_DEFAULT_REJECTED_BY_VALIDATE_ERROR"


def test_a_rule_that_accepts_the_calculated_default_is_kept(width_class, height_class) -> None:
    accepting = create_simple_object(
        "Accepting",
        inners=(width_class, height_class),
        value_type=int,
        logic=lambda width, height: width * height,
        validate=lambda value: value > 0,
    )

    assert accepting.validate(5, return_bool=True) is True
    assert accepting.validate(-5, return_bool=True) is False


# The profile of an instance and the base class that goes with it.
def test_the_profile_of_a_composite_instance(area_class) -> None:
    profile = area_class.meta.build_profile(as_atom=False, mutable=True)

    assert (profile.is_atom, profile.mutable, profile.default, profile.names_unique) == (False, True, 6, True)


def test_the_profile_of_an_instance_without_unique_names(outer_class) -> None:
    profile = outer_class.meta.build_profile(as_atom=False, mutable=True)

    assert profile.names_unique is False


def test_an_atom_has_one_node_so_its_names_are_unique(outer_class) -> None:
    profile = outer_class.meta.build_profile(as_atom=True, mutable=True)

    assert profile.is_atom is True
    assert profile.names_unique is True


def test_an_immutable_instance_of_a_hashable_default_has_a_profile(area_class) -> None:
    assert area_class.meta.build_profile(as_atom=False, mutable=False).mutable is False


def test_the_profile_does_not_check_the_hashing_of_the_default(width_class) -> None:
    listing = create_simple_object("Listing", inners=(width_class,), value_type=list, logic=lambda width: [width])

    assert listing.meta.build_profile(as_atom=False, mutable=False).default == [2]
    assert listing.meta.build_profile(as_atom=False, mutable=True).default == [2]


@pytest.mark.parametrize("as_atom", [False, True], ids=["composite", "atom"])
@pytest.mark.parametrize("mutable", [True, False], ids=["mutable", "immutable"])
def test_an_instance_with_an_unhashable_default_is_refused_by_the_constant_layer(width_class, mutable, as_atom) -> None:
    listing = create_simple_object("Listing", inners=(width_class,), value_type=list, logic=lambda width: [width])

    with pytest.raises(SimpleInitializationError) as caught:
        listing(mutable=mutable, as_atom=as_atom)

    assert caught.value.error_name == "CONSTANT_META_UNHASHABLE_DEFAULT_ERROR"


@pytest.mark.parametrize(
    ("as_atom", "mutable", "attribute"),
    [
        (False, True, "composite_class_mutable"),
        (False, False, "composite_class_immutable"),
        (True, True, "atom_class_mutable"),
        (True, False, "atom_class_immutable"),
    ],
)
def test_the_base_class_follows_the_profile(area_class, as_atom, mutable, attribute) -> None:
    meta = area_class.meta
    profile = meta.build_profile(as_atom=as_atom, mutable=mutable)

    assert meta.instance_base_class(profile) is getattr(meta, attribute)


# The composite classes are made when somebody first asks for them, and then kept.
def test_the_composite_classes_are_not_made_before_they_are_needed(width_class, height_class) -> None:
    fresh = create_simple_object("Fresh", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width + height)

    assert fresh.meta._composite_class_mutable is UNSET
    assert fresh.meta._composite_class_immutable is UNSET


def test_the_mutable_composite_class_is_made_once(area_class) -> None:
    first = area_class.meta.composite_class_mutable

    assert area_class.meta.composite_class_mutable is first
    assert first.__name__ == "AreaCompositeMutableBase"


def test_the_immutable_composite_class_is_made_once(area_class) -> None:
    first = area_class.meta.composite_class_immutable

    assert area_class.meta.composite_class_immutable is first
    assert first.__name__ == "AreaCompositeImmutableBase"


def test_the_two_composite_classes_are_different(area_class) -> None:
    assert area_class.meta.composite_class_mutable is not area_class.meta.composite_class_immutable


def test_asking_for_one_does_not_make_the_other(width_class, height_class) -> None:
    fresh = create_simple_object("Fresh", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width + height)

    fresh.meta.composite_class_mutable

    assert fresh.meta._composite_class_immutable is UNSET


class _OtherThreadWins:
    """A lock that, while it is waited for, lets another thread store the class first."""

    def __init__(self, meta, attribute: str, made) -> None:
        self.meta, self.attribute, self.made = meta, attribute, made

    def __enter__(self):
        object.__setattr__(self.meta, self.attribute, self.made)

    def __exit__(self, *exc) -> None:
        return None


@pytest.mark.parametrize("variant", ["mutable", "immutable"])
def test_a_class_that_another_thread_stored_while_the_lock_was_awaited_is_not_made_again(
    monkeypatch, width_class, height_class, variant
) -> None:
    from simplibs.object import SimpleObjectMetadata as module

    fresh = create_simple_object("Fresh", inners=(width_class, height_class), value_type=int, logic=lambda width, height: width + height)
    made_elsewhere = object()
    monkeypatch.setattr(module, "_COMPOSITE_CLASS_LOCK", _OtherThreadWins(fresh.meta, f"_composite_class_{variant}", made_elsewhere))

    assert getattr(fresh.meta, f"composite_class_{variant}") is made_elsewhere
