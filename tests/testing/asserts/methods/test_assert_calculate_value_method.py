from types import SimpleNamespace

import pytest

from simplibs.object.testing.asserts.methods import assert_calculate_value_method
from simplibs.sentinels import UNSET

NAME = "test_calculate_value::"


def make_fake(inner_class, calculate, default=2):
    """A class that has the three things the check reads: the inners, the default and `calculate_value`."""
    return type(
        "Fake",
        (),
        {"meta": SimpleNamespace(inners=(inner_class,), default=default), "calculate_value": staticmethod(calculate)},
    )


def test_a_correct_composite_passes_every_step(recorder, area_class) -> None:
    assert_calculate_value_method(recorder, area_class)

    assert recorder.passed == [NAME + "prepare_parameters", NAME + "calculate_value", NAME + "compare_with_default"]
    assert recorder.failed == {}


def test_the_intro_is_the_start_of_every_name(recorder, area_class) -> None:
    assert_calculate_value_method(recorder, area_class, intro="case: ")

    assert all(name.startswith("case: " + NAME) for name in recorder.passed)
    assert len(recorder.passed) == 3


def test_the_inner_defaults_are_the_arguments_of_the_calculation(recorder, width_class) -> None:
    received: list[dict] = []
    fake = make_fake(width_class, lambda **kwargs: received.append(kwargs) or 2)

    assert_calculate_value_method(recorder, fake)

    assert received == [{"width": 2}]


@pytest.mark.parametrize("not_a_composite", ["width_class", "plain_object"], ids=["atom", "no-meta"])
def test_a_class_without_inners_fails_at_the_first_step_and_stops(recorder, request, not_a_composite) -> None:
    test_class = request.getfixturevalue("width_class") if not_a_composite == "width_class" else int

    assert_calculate_value_method(recorder, test_class)

    assert recorder.passed == []
    assert list(recorder.failed) == [NAME + "prepare_parameters"]
    assert "must define at least one inner component" in recorder.failed[NAME + "prepare_parameters"]


def test_a_calculation_that_raises_fails_and_the_comparison_is_not_made(recorder, width_class) -> None:
    def calculate(**kwargs):
        raise ValueError("boom")

    assert_calculate_value_method(recorder, make_fake(width_class, calculate))

    assert recorder.passed == [NAME + "prepare_parameters"]
    assert list(recorder.failed) == [NAME + "calculate_value"]
    assert recorder.failed[NAME + "calculate_value"].endswith("calculate_value raised an unexpected exception on 'Fake': boom")


def test_a_calculation_that_gives_unset_ends_the_check_without_a_comparison(recorder, width_class) -> None:
    assert_calculate_value_method(recorder, make_fake(width_class, lambda **kwargs: UNSET))

    assert recorder.passed == [NAME + "prepare_parameters", NAME + "calculate_value"]
    assert recorder.failed == {}


def test_a_result_that_differs_from_the_default_fails_the_comparison(recorder, width_class) -> None:
    assert_calculate_value_method(recorder, make_fake(width_class, lambda **kwargs: 5, default=2))

    assert recorder.passed == [NAME + "prepare_parameters", NAME + "calculate_value"]
    assert recorder.failed == {
        NAME + "compare_with_default": "Calculated value '5' does not match class default '2' for 'Fake'."
    }


def test_a_result_of_another_type_but_equal_value_passes_the_comparison(recorder, width_class) -> None:
    assert_calculate_value_method(recorder, make_fake(width_class, lambda **kwargs: 2.0, default=2))

    assert recorder.failed == {}


def test_without_verbose_a_failed_step_raises_at_once(recorder, width_class) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_calculate_value_method(recorder, width_class, verbose=False)

    assert recorder.passed == []
    assert recorder.failed == {}


def test_without_verbose_a_correct_class_passes_quietly(recorder, area_class) -> None:
    assert_calculate_value_method(recorder, area_class, verbose=False)

    assert recorder.passed == []
    assert recorder.failed == {}


def test_with_the_real_subtests_a_correct_class_passes(subtests, area_class, volume_class) -> None:
    assert_calculate_value_method(subtests, area_class)
    assert_calculate_value_method(subtests, volume_class)
