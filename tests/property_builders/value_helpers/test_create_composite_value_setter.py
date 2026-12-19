import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import settings as constant_settings
from simplibs.object.property_builders.value_helpers import create_composite_value_setter


@pytest.fixture
def hook_calls(monkeypatch):
    """Put a recording hook in place of `on_value_change` of the constant layer; the test gets the list of its calls."""
    calls: list[tuple] = []
    monkeypatch.setattr(constant_settings, "on_value_change", lambda cls, value, event: calls.append((cls, value, event)))
    return calls


def test_it_stores_the_value_and_pushes_it_down_into_the_inners(area_class, area) -> None:
    setter = create_composite_value_setter(area_class.meta)

    setter(area, 12)

    assert (area.value, area.width, area.height) == (12, 4, 3)


def test_it_returns_nothing(area_class, area) -> None:
    assert create_composite_value_setter(area_class.meta)(area, 12) is None


def test_with_a_path_it_sets_the_inner_composite_and_the_change_goes_up(area_class, volume) -> None:
    setter = create_composite_value_setter(area_class.meta, ("_area",))

    setter(volume, 12)

    assert (volume.area, volume.area_instance.width, volume.value) == (12, 4, 24)


def test_the_setter_knows_the_type_of_the_composite(area_class) -> None:
    assert create_composite_value_setter(area_class.meta).__annotations__ == {"value": int, "return": None}


def test_every_changed_node_is_reported_to_the_hook_with_its_declared_class_and_the_inners_come_first(
    width_class, area_class, area, hook_calls,
) -> None:
    create_composite_value_setter(area_class.meta)(area, 12)

    assert hook_calls == [(width_class, 4, "set"), (area_class, 12, "set")]
    assert all(cls is not type(area) for cls, _, _ in hook_calls)


def test_a_write_of_the_value_it_already_holds_is_not_reported_to_the_hook(area_class, area, hook_calls) -> None:
    create_composite_value_setter(area_class.meta)(area, 6)

    assert hook_calls == []


def test_the_hook_gets_the_value_that_was_stored_not_the_one_that_was_passed(
    width_class, area_class, area, hook_calls,
) -> None:
    setter = create_composite_value_setter(area_class.meta)
    setter(area, 12)
    hook_calls.clear()

    setter(area, None)

    assert hook_calls == [(width_class, 2, "set"), (area_class, 6, "set")]


def test_a_write_of_the_held_value_changes_nothing_and_the_inners_keep_their_split(area_class, area, hook_calls) -> None:
    area.width_instance._value = 9  # an inner out of step, set behind the back of the composite

    create_composite_value_setter(area_class.meta)(area, 6)

    assert (area.value, area.width, area.height) == (6, 9, 3)
    assert hook_calls == []


def test_the_change_of_the_inner_composite_is_reported_to_the_hook_together_with_its_own_inners(
    width_class, area_class, volume_class, volume, hook_calls,
) -> None:
    create_composite_value_setter(area_class.meta, ("_area",))(volume, 12)

    assert hook_calls == [(width_class, 4, "set"), (area_class, 12, "set"), (volume_class, 24, "set")]


def test_a_locked_instance_refuses_and_nothing_changes(area_class, area, hook_calls) -> None:
    area._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        create_composite_value_setter(area_class.meta)(area, 12)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert (area.value, area.width, area.height) == (6, 2, 3)
    assert hook_calls == []


def test_the_card_of_a_locked_instance_names_the_instance(area_class, area) -> None:
    area._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        create_composite_value_setter(area_class.meta)(area, 12)

    assert "AreaInstance" in caught.value.problem


def test_a_composite_that_cannot_decompose_refuses_and_nothing_changes(plain_class, hook_calls) -> None:
    plain = plain_class()

    with pytest.raises(SimpleRuntimeError) as caught:
        create_composite_value_setter(plain_class.meta)(plain, 12)

    assert caught.value.error_name == "OBJECT_COMPOSITE_NOT_DECOMPOSABLE_ERROR"
    assert plain.value == 6
    assert hook_calls == []


@pytest.mark.parametrize("value", ["x", 1.5, [12]], ids=["text", "float", "list"])
def test_a_value_of_another_type_refuses_and_nothing_changes(area_class, area, hook_calls, value) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        create_composite_value_setter(area_class.meta)(area, value)

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"
    assert (area.value, area.width, area.height) == (6, 2, 3)
    assert hook_calls == []


def test_none_sets_the_default_and_the_inners_follow(area_class, area) -> None:
    setter = create_composite_value_setter(area_class.meta)
    setter(area, 12)

    setter(area, None)

    assert (area.value, area.width, area.height) == (6, 2, 3)
