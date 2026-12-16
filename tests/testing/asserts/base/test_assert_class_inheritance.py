import pytest

from simplibs.object.testing.asserts.base import assert_class_inheritance

NAME = "test_class_inheritance::"


def test_a_composite_class_passes(recorder, area_class) -> None:
    assert_class_inheritance(recorder, area_class)

    assert recorder.passed == [NAME + "test_inheritance_simple_object"]
    assert recorder.failed == {}


def test_a_constant_class_is_checked_by_the_check_of_the_constants(recorder, width_class) -> None:
    assert_class_inheritance(recorder, width_class)

    assert recorder.passed == [NAME + "test_inheritance_simple_constant"]
    assert recorder.failed == {}


def test_a_class_with_inners_that_is_not_a_simple_object_fails(recorder) -> None:
    impostor = type("Impostor", (), {"_inners": ()})

    assert_class_inheritance(recorder, impostor)

    assert recorder.passed == []
    assert list(recorder.failed) == [NAME + "test_inheritance_simple_object"]
    assert "derived from SimpleObject" in recorder.failed[NAME + "test_inheritance_simple_object"]


def test_an_instance_with_inners_is_not_a_class_and_fails(recorder, area) -> None:
    assert_class_inheritance(recorder, area)

    assert list(recorder.failed) == [NAME + "test_inheritance_simple_object"]


@pytest.mark.parametrize("not_a_constant", [int, str, object], ids=["int", "str", "object"])
def test_a_class_without_inners_that_is_not_a_constant_fails(recorder, not_a_constant) -> None:
    assert_class_inheritance(recorder, not_a_constant)

    assert recorder.passed == []
    assert list(recorder.failed) == [NAME + "test_inheritance_simple_constant"]


def test_the_intro_is_the_start_of_the_name(recorder, area_class, width_class) -> None:
    assert_class_inheritance(recorder, area_class, intro="case: ")
    assert_class_inheritance(recorder, width_class, intro="case: ")

    assert recorder.passed == [
        "case: " + NAME + "test_inheritance_simple_object",
        "case: " + NAME + "test_inheritance_simple_constant",
    ]


def test_without_verbose_a_failed_check_raises_at_once(recorder) -> None:
    impostor = type("Impostor", (), {"_inners": ()})

    with pytest.raises(AssertionError):
        assert_class_inheritance(recorder, impostor, verbose=False)

    assert recorder.passed == []
    assert recorder.failed == {}


def test_without_verbose_a_constant_that_fails_raises_at_once(recorder) -> None:
    with pytest.raises(AssertionError):
        assert_class_inheritance(recorder, int, verbose=False)


def test_with_the_real_subtests_a_correct_class_passes(subtests, area_class, width_class) -> None:
    assert_class_inheritance(subtests, area_class)
    assert_class_inheritance(subtests, width_class)
