import pytest

from simplibs.object.testing import InnerValue
from simplibs.object.testing.asserts.base import resolve_inner_target

NAME = "resolve"


def test_a_path_gives_the_inner_instance_and_the_value(recorder, area) -> None:
    result = resolve_inner_target(recorder, area, InnerValue("width", 10), name=NAME)

    assert result == (area.width_instance, 10)
    assert result[0] is area.width_instance
    assert recorder.passed == [NAME]
    assert recorder.failed == {}


def test_a_path_through_a_composite_gives_the_deeper_inner(recorder, volume) -> None:
    inner, value = resolve_inner_target(recorder, volume, InnerValue("area.width", 4), name=NAME)

    assert inner is volume.area_instance.width_instance
    assert value == 4


def test_a_path_that_leads_nowhere_is_a_failed_check_and_gives_nothing(recorder, area) -> None:
    result = resolve_inner_target(recorder, area, InnerValue("nowhere", 10), name=NAME)

    assert result is None
    assert recorder.passed == []
    assert recorder.failed == {NAME: "Path 'nowhere' does not lead to an inner instance of 'Area'."}


def test_the_name_of_the_subtest_is_the_one_that_was_given(recorder, area) -> None:
    resolve_inner_target(recorder, area, InnerValue("width", 10), name="case: test_value_change::resolve_inner")

    assert recorder.passed == ["case: test_value_change::resolve_inner"]


def test_without_the_verbose_mode_a_path_that_leads_nowhere_fails_at_once(recorder, area) -> None:
    with pytest.raises(pytest.fail.Exception, match="Path 'nowhere' does not lead"):
        resolve_inner_target(recorder, area, InnerValue("nowhere", 10), name=NAME, verbose=False)

    assert recorder.passed == []
    assert recorder.failed == {}


def test_without_the_verbose_mode_a_good_path_records_nothing(recorder, area) -> None:
    result = resolve_inner_target(recorder, area, InnerValue("width", 10), name=NAME, verbose=False)

    assert result == (area.width_instance, 10)
    assert recorder.passed == []
