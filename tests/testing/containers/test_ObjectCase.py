import dataclasses
import sys

import pytest

from simplibs.object.testing.containers import InnerValue, ObjectCase
from simplibs.sentinels import UNSET

assert_module = sys.modules["simplibs.object.testing.assert_simple_object"]


def test_it_has_these_fields_and_defaults() -> None:
    fields = {field.name: field.default for field in dataclasses.fields(ObjectCase)}

    assert list(fields) == [
        "test_class",
        "mixins",
        "test_value_change",
        "test_reactivity_up",
        "test_reactivity_down",
        "test_mutability",
        "test_immutability",
    ]
    assert fields["test_class"] is dataclasses.MISSING
    assert all(fields[name] is UNSET for name in list(fields)[1:])


def test_the_class_under_test_is_required(area_class) -> None:
    with pytest.raises(TypeError):
        ObjectCase()
    with pytest.raises(TypeError):
        ObjectCase(area_class, UNSET)


def test_every_field_is_keyword_only(area_class) -> None:
    with pytest.raises(TypeError):
        ObjectCase(area_class, ())


def test_it_keeps_what_it_is_given(area_class) -> None:
    payload = InnerValue("width", 5)

    case = ObjectCase(test_class=area_class, test_reactivity_up=payload, test_value_change=3)

    assert case.test_class is area_class
    assert case.test_reactivity_up is payload
    assert case.test_value_change == 3
    assert case.test_immutability is UNSET


def test_it_has_no_dict_because_it_uses_slots(area_class) -> None:
    assert not hasattr(ObjectCase(test_class=area_class), "__dict__")


def test_run_test_hands_everything_to_the_master_assert(monkeypatch, area_class) -> None:
    received: list[tuple] = []
    monkeypatch.setattr(assert_module, "assert_simple_object", lambda *args, **kwargs: received.append((args, kwargs)) or "instance")
    up = InnerValue("width", 5)
    case = ObjectCase(
        test_class=area_class,
        mixins=("mixin",),
        test_value_change=12,
        test_reactivity_up=up,
        test_reactivity_down=24,
        test_mutability=6,
        test_immutability=9,
    )

    result = case.run_test("the-subtests", verbose=False, intro="case: ", deep_check=False)

    assert result == "instance"
    assert received == [
        (
            ("the-subtests", area_class),
            {
                "mixins": ("mixin",),
                "test_value_change": 12,
                "test_reactivity_up": up,
                "test_reactivity_down": 24,
                "test_mutability": 6,
                "test_immutability": 9,
                "verbose": False,
                "intro": "case: ",
                "deep_check": False,
            },
        )
    ]


def test_run_test_asks_for_a_verbose_deep_check_by_default(monkeypatch, area_class) -> None:
    received: list[dict] = []
    monkeypatch.setattr(assert_module, "assert_simple_object", lambda *args, **kwargs: received.append(kwargs))

    ObjectCase(test_class=area_class).run_test("the-subtests")

    assert received[0]["verbose"] is True
    assert received[0]["intro"] == ""
    assert received[0]["deep_check"] is True
    assert received[0]["mixins"] is UNSET
