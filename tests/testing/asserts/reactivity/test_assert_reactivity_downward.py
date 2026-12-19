import sys
from types import SimpleNamespace

import pytest

from simplibs.object.testing.asserts.reactivity import assert_reactivity_downward

NAME = "test_reactivity_downward::"
downward_module = sys.modules["simplibs.object.testing.asserts.reactivity.assert_reactivity_downward"]


@pytest.fixture
def value_change_calls(monkeypatch) -> list[tuple]:
    """Put a recording stand-in in place of `assert_value_change`; the test gets the list of its calls."""
    calls: list[tuple] = []
    monkeypatch.setattr(downward_module, "assert_value_change", lambda *args, **kwargs: calls.append((args, kwargs)))
    return calls


def make_fake(width_class, *, decompose, inner_values=(4,), is_constant=False, is_decomposable=True):
    """An instance that has what the check reads: the metadata, `decompose_value` and the values of the inners."""
    meta = SimpleNamespace(
        is_constant=is_constant,
        is_decomposable=is_decomposable,
        class_name="Fake",
        inners=(width_class,),
    )
    return SimpleNamespace(meta=meta, decompose_value=decompose, width=inner_values[0])


def test_a_correct_composite_passes_every_step(recorder, area) -> None:
    assert_reactivity_downward(recorder, area, new_value=24)

    assert recorder.passed[:2] == [NAME + "is_composite", NAME + "supports_decompose"]
    assert [name for name in recorder.passed if name.startswith(NAME)] == [
        NAME + "is_composite",
        NAME + "supports_decompose",
        NAME + "apply_composite_value",
        NAME + "compute_expected",
        NAME + "compare_inners",
    ]
    assert recorder.failed == {}
    assert (area.width, area.height) == (8, 3)


def test_a_two_level_composite_passes(recorder, volume) -> None:
    assert_reactivity_downward(recorder, volume, new_value=24)

    assert recorder.failed == {}
    assert (volume.area, volume.depth) == (12, 2)


def test_the_intro_is_the_start_of_every_name(recorder, area) -> None:
    assert_reactivity_downward(recorder, area, new_value=24, intro="case: ")

    assert all(name.startswith("case: ") for name in recorder.passed)


def test_a_constant_fails_the_first_step_and_stops(recorder, width_class, value_change_calls) -> None:
    assert_reactivity_downward(recorder, width_class(), new_value=5)

    assert recorder.passed == []
    assert list(recorder.failed) == [NAME + "is_composite"]
    assert "Cannot test downward reactivity on atomic constant" in recorder.failed[NAME + "is_composite"]
    assert value_change_calls == []


def test_a_composite_that_cannot_decompose_fails_the_second_step_and_stops(recorder, plain_class, value_change_calls) -> None:
    assert_reactivity_downward(recorder, plain_class(), new_value=5)

    assert recorder.passed == [NAME + "is_composite"]
    assert list(recorder.failed) == [NAME + "supports_decompose"]
    assert "does not define a decomposition method" in recorder.failed[NAME + "supports_decompose"]
    assert value_change_calls == []


def test_the_change_is_applied_through_the_assert_of_the_value_change(recorder, width_class, value_change_calls) -> None:
    fake = make_fake(width_class, decompose=lambda value: (4,))

    assert_reactivity_downward(recorder, fake, new_value=24, intro="case: ")

    assert value_change_calls == [((recorder, fake), {"value": 24, "verbose": True, "intro": "case: "})]


@pytest.mark.parametrize(
    ("verbose", "verbose_value_change", "expected"),
    [(True, True, True), (True, False, False), (False, True, False), (False, False, False)],
)
def test_the_nested_assert_is_verbose_only_when_both_flags_are_(recorder, width_class, value_change_calls, verbose, verbose_value_change, expected) -> None:
    fake = make_fake(width_class, decompose=lambda value: (4,))

    assert_reactivity_downward(recorder, fake, new_value=24, verbose=verbose, verbose_value_change=verbose_value_change)

    assert value_change_calls[0][1]["verbose"] is expected


def test_the_decomposition_of_the_new_value_is_what_the_inners_are_compared_with(recorder, width_class, value_change_calls) -> None:
    received: list = []
    fake = make_fake(width_class, decompose=lambda value: received.append(value) or (4,), inner_values=(4,))

    assert_reactivity_downward(recorder, fake, new_value=24)

    assert received == [24]
    assert recorder.failed == {}


def test_a_decomposition_that_raises_fails_and_the_comparison_is_not_made(recorder, width_class, value_change_calls) -> None:
    def decompose(value):
        raise ValueError("boom")

    assert_reactivity_downward(recorder, make_fake(width_class, decompose=decompose), new_value=24)

    assert list(recorder.failed) == [NAME + "compute_expected"]
    assert recorder.failed[NAME + "compute_expected"].endswith("decompose_value raised an unexpected exception on 'Fake': boom")
    assert NAME + "compare_inners" not in recorder.passed


def test_a_decomposition_that_gives_none_ends_the_check_without_a_comparison(recorder, width_class, value_change_calls) -> None:
    assert_reactivity_downward(recorder, make_fake(width_class, decompose=lambda value: None), new_value=24)

    assert recorder.failed == {}
    assert NAME + "compute_expected" in recorder.passed
    assert NAME + "compare_inners" not in recorder.passed


@pytest.mark.parametrize("wrong", [(4, 5), (), (4, 5, 6)], ids=["one-too-many", "empty", "two-too-many"])
def test_a_decomposition_with_the_wrong_number_of_items_fails_the_comparison(recorder, width_class, value_change_calls, wrong) -> None:
    assert_reactivity_downward(recorder, make_fake(width_class, decompose=lambda value: wrong), new_value=24)

    assert recorder.failed == {
        NAME + "compare_inners": f"decompose_value returned {len(wrong)} values for 'Fake', but the class has 1 inner components."
    }


def test_an_inner_that_does_not_hold_the_decomposed_value_fails_the_comparison(recorder, width_class, value_change_calls) -> None:
    fake = make_fake(width_class, decompose=lambda value: (9,), inner_values=(4,))

    assert_reactivity_downward(recorder, fake, new_value=24)

    assert recorder.failed == {
        NAME + "compare_inners": "Downward reactivity state mismatch for inner property 'width': expected 9, got 4."
    }


def test_a_real_composite_whose_decompose_is_not_the_reverse_of_its_logic_is_reported(recorder, lossy_area_class) -> None:
    # The composite holds what its inners say (1 * 1), so the value that was written does not come back
    lossy = lossy_area_class()

    assert_reactivity_downward(recorder, lossy, new_value=24)

    assert "assert_value_change::value_changed" in recorder.failed
    assert "expected 24, got 1" in recorder.failed["assert_value_change::value_changed"]
    assert lossy.value == 1


def test_without_verbose_a_failed_step_raises_at_once(recorder, width_class) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_reactivity_downward(recorder, width_class(), new_value=5, verbose=False)

    assert recorder.failed == {}


def test_with_the_real_subtests_a_correct_composite_passes(subtests, area, volume) -> None:
    assert_reactivity_downward(subtests, area, new_value=24)
    assert_reactivity_downward(subtests, volume, new_value=24)
