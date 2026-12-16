import sys

import pytest

from simplibs.object.testing.asserts.reactivity import assert_reactivity_upward
from simplibs.object.testing.containers import InnerValue

NAME = "test_reactivity_upward::"
upward_module = sys.modules["simplibs.object.testing.asserts.reactivity.assert_reactivity_upward"]


@pytest.fixture
def value_change_calls(monkeypatch) -> list[tuple]:
    """Record the calls of `assert_value_change` and let the real one do its work; the test gets the list of the calls."""
    calls: list[tuple] = []
    real = upward_module.assert_value_change

    def recording(*args, **kwargs):
        calls.append((args, kwargs))
        return real(*args, **kwargs)

    monkeypatch.setattr(upward_module, "assert_value_change", recording)
    return calls


def own(names: list[str]) -> list[str]:
    return [name for name in names if name.startswith(NAME)]


def test_a_correct_composite_passes_every_step(recorder, area) -> None:
    assert_reactivity_upward(recorder, area, new_value=InnerValue("width", 10))

    assert own(recorder.passed) == [
        NAME + "capture_original_composite",
        NAME + "validate_input_type",
        NAME + "resolve_inner",
        NAME + "apply_inner_value",
        NAME + "composite_changed",
    ]
    assert recorder.failed == {}
    assert area.value == 30


def test_a_deeper_inner_is_reached_through_its_path(recorder, volume) -> None:
    assert_reactivity_upward(recorder, volume, new_value=InnerValue("area.width", 10))

    assert recorder.failed == {}
    assert volume.value == 60


def test_the_intro_is_the_start_of_every_own_name(recorder, area) -> None:
    assert_reactivity_upward(recorder, area, new_value=InnerValue("width", 10), intro="case: ")

    assert all(name.startswith("case: ") for name in recorder.passed)
    assert len(own([name.removeprefix("case: ") for name in recorder.passed])) == 5


@pytest.mark.parametrize("not_an_inner_value", [10, "width", ("width", 10), None], ids=["number", "text", "tuple", "none"])
def test_a_value_that_is_not_an_inner_value_fails_and_stops(recorder, area, value_change_calls, not_an_inner_value) -> None:
    assert_reactivity_upward(recorder, area, new_value=not_an_inner_value)

    assert own(recorder.passed) == [NAME + "capture_original_composite"]
    assert list(recorder.failed) == [NAME + "validate_input_type"]
    assert "requires an InnerValue container" in recorder.failed[NAME + "validate_input_type"]
    assert value_change_calls == []


def test_the_change_is_applied_to_the_inner_instance_through_the_assert_of_the_value_change(recorder, area, value_change_calls) -> None:
    assert_reactivity_upward(recorder, area, new_value=InnerValue("width", 10), intro="case: ")

    assert value_change_calls == [
        ((recorder, area.width_instance), {"value": 10, "verbose": True, "intro": "case: "}),
    ]


def test_a_deeper_inner_is_given_to_the_assert_of_the_value_change_itself(recorder, volume, value_change_calls) -> None:
    assert_reactivity_upward(recorder, volume, new_value=InnerValue("area.width", 10))

    assert value_change_calls[0][0][1] is volume.area_instance.width_instance


@pytest.mark.parametrize("path", ["nowhere", "area.width", "width.width"], ids=["unknown", "composite-path-on-a-flat-one", "atom-has-no-inner"])
def test_a_path_that_leads_nowhere_fails_and_stops(recorder, area, value_change_calls, path) -> None:
    assert_reactivity_upward(recorder, area, new_value=InnerValue(path, 10))

    assert own(recorder.passed) == [NAME + "capture_original_composite", NAME + "validate_input_type"]
    assert list(recorder.failed) == [NAME + "resolve_inner"]
    assert recorder.failed[NAME + "resolve_inner"] == f"Path '{path}' does not lead to an inner instance of 'Area'."
    assert value_change_calls == []
    assert area.value == 6


@pytest.mark.parametrize(
    ("verbose", "verbose_value_change", "expected"),
    [(True, True, True), (True, False, False), (False, True, False), (False, False, False)],
)
def test_the_nested_assert_is_verbose_only_when_both_flags_are_(recorder, area, value_change_calls, verbose, verbose_value_change, expected) -> None:
    assert_reactivity_upward(
        recorder, area, new_value=InnerValue("width", 10), verbose=verbose, verbose_value_change=verbose_value_change
    )

    assert value_change_calls[0][1]["verbose"] is expected


def test_a_change_that_leaves_the_root_unchanged_fails_the_last_step(recorder, area) -> None:
    assert_reactivity_upward(recorder, area, new_value=InnerValue("width", 2))

    assert list(recorder.failed)[-1] == NAME + "composite_changed"
    assert "Composite root value on 'Area' remained unchanged (6)" in recorder.failed[NAME + "composite_changed"]


def test_a_composite_that_does_not_recalculate_fails_the_last_step(recorder, area, monkeypatch) -> None:
    monkeypatch.setattr(type(area), "_recalculate_self", lambda self: None)

    assert_reactivity_upward(recorder, area, new_value=InnerValue("width", 10))

    assert NAME + "composite_changed" in recorder.failed
    assert "upward reactivity is broken" in recorder.failed[NAME + "composite_changed"]
    assert area.value == 6


def test_without_verbose_a_failed_step_raises_at_once(recorder, area) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_reactivity_upward(recorder, area, new_value=10, verbose=False)

    assert recorder.failed == {}


def test_with_the_real_subtests_a_correct_composite_passes(subtests, area, volume) -> None:
    assert_reactivity_upward(subtests, area, new_value=InnerValue("width", 10))
    assert_reactivity_upward(subtests, volume, new_value=InnerValue("area.height", 10))
