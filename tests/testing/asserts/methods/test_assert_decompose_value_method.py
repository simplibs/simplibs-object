from types import SimpleNamespace

import pytest

from simplibs.object.testing.asserts.methods import assert_decompose_value_method
from simplibs.sentinels import UNSET

NAME = "test_decompose_value::"


def make_fake(inner_class, decompose, default=2):
    """A class that has the three things the check reads: the inners, the default and `decompose_value`."""
    return type(
        "Fake",
        (),
        {"meta": SimpleNamespace(inners=(inner_class,), default=default), "decompose_value": staticmethod(decompose)},
    )


def test_a_correct_composite_passes_every_step(recorder, area_class) -> None:
    assert_decompose_value_method(recorder, area_class)

    assert recorder.passed == [NAME + "prepare_expected", NAME + "decompose_value", NAME + "compare_with_expected"]
    assert recorder.failed == {}


def test_the_intro_is_the_start_of_every_name(recorder, area_class) -> None:
    assert_decompose_value_method(recorder, area_class, intro="case: ")

    assert all(name.startswith("case: " + NAME) for name in recorder.passed)
    assert len(recorder.passed) == 3


def test_the_default_of_the_class_is_what_is_decomposed(recorder, width_class) -> None:
    received: list = []
    fake = make_fake(width_class, lambda value: received.append(value) or (2,), default=2)

    assert_decompose_value_method(recorder, fake)

    assert received == [2]


@pytest.mark.parametrize("kind", ["atom", "no-meta"])
def test_a_class_without_inners_fails_at_the_first_step_and_stops(recorder, width_class, kind) -> None:
    assert_decompose_value_method(recorder, width_class if kind == "atom" else int)

    assert recorder.passed == []
    assert list(recorder.failed) == [NAME + "prepare_expected"]
    assert "must define at least one inner component" in recorder.failed[NAME + "prepare_expected"]


def test_a_decomposition_that_raises_fails_and_the_comparison_is_not_made(recorder, width_class) -> None:
    def decompose(value):
        raise ValueError("boom")

    assert_decompose_value_method(recorder, make_fake(width_class, decompose))

    assert recorder.passed == [NAME + "prepare_expected"]
    assert list(recorder.failed) == [NAME + "decompose_value"]
    assert recorder.failed[NAME + "decompose_value"].endswith("decompose_value raised an unexpected exception on 'Fake': boom")


def test_a_decomposition_that_gives_unset_ends_the_check_without_a_comparison(recorder, width_class) -> None:
    assert_decompose_value_method(recorder, make_fake(width_class, lambda value: UNSET))

    assert recorder.passed == [NAME + "prepare_expected", NAME + "decompose_value"]
    assert recorder.failed == {}


@pytest.mark.parametrize("wrong", [(5,), (2, 3), [2], ()], ids=["other-value", "too-long", "list", "empty"])
def test_a_result_that_differs_from_the_inner_defaults_fails_the_comparison(recorder, width_class, wrong) -> None:
    assert_decompose_value_method(recorder, make_fake(width_class, lambda value: wrong))

    assert recorder.passed == [NAME + "prepare_expected", NAME + "decompose_value"]
    assert recorder.failed == {
        NAME + "compare_with_expected": f"Decomposed payload '{wrong!r}' does not match expected inner defaults '(2,)' for 'Fake'."
    }


def test_without_verbose_a_failed_step_raises_at_once(recorder, width_class) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_decompose_value_method(recorder, width_class, verbose=False)

    assert recorder.passed == []
    assert recorder.failed == {}


def test_without_verbose_a_correct_class_passes_quietly(recorder, area_class) -> None:
    assert_decompose_value_method(recorder, area_class, verbose=False)

    assert recorder.passed == []
    assert recorder.failed == {}


def test_with_the_real_subtests_a_correct_class_passes(subtests, area_class, volume_class) -> None:
    assert_decompose_value_method(subtests, area_class)
    assert_decompose_value_method(subtests, volume_class)
