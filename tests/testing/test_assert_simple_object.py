import itertools
import sys

import pytest

from simplibs.object import create_simple_object
from simplibs.object.testing import InnerValue, assert_simple_object
from simplibs.sentinels import UNSET

master = sys.modules["simplibs.object.testing.assert_simple_object"]

STAGES = [
    "assert_class_inheritance",
    "assert_user_instance_creation",
    "assert_value_change",
    "assert_reactivity_upward",
    "assert_reactivity_downward",
    "assert_mutable_behavior",
    "assert_immutable_behavior",
    "assert_instance_creation",
    "assert_validate_method",
    "assert_calculate_value_method",
    "assert_decompose_value_method",
]


class Pipeline(list):
    """The calls of the stand-ins, with the state that the stand-ins read."""

    def __init__(self) -> None:
        super().__init__()
        self.state: dict = {"instance": "the-instance"}


@pytest.fixture
def pipeline(monkeypatch):
    """Put a recording stand-in in place of every stage of the master assert.

    The test gets the list of the calls as `(stage, args, kwargs)` and a dict whose key `instance` is what the
    creation of the user instance gives.
    """
    calls = Pipeline()

    def make(stage):
        def recording(*args, **kwargs):
            calls.append((stage, args, kwargs))
            return calls.state["instance"] if stage == "assert_user_instance_creation" else None

        return recording

    for stage in STAGES:
        monkeypatch.setattr(master, stage, make(stage))
    return calls


def stages(calls) -> list[str]:
    return [stage for stage, _, _ in calls]


def kwargs_of(calls, stage) -> dict:
    return next(kwargs for name, _, kwargs in calls if name == stage)


# The shallow stages and the deep stages of a composite.
def test_by_default_a_composite_gets_the_shallow_and_the_deep_stages(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class)

    assert stages(pipeline) == [
        "assert_class_inheritance",
        "assert_user_instance_creation",
        "assert_instance_creation",
        "assert_calculate_value_method",
        "assert_decompose_value_method",
    ]


def test_every_stage_gets_the_subtests_and_the_class_first(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class)

    assert all(args == ("the-subtests", area_class) for _, args, _ in pipeline)


def test_every_stage_gets_the_verbosity_and_the_intro(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, verbose=False, intro="case: ")

    assert all(kwargs["verbose"] is False and kwargs["intro"] == "case: " for _, _, kwargs in pipeline)


def test_the_creation_of_the_user_instance_gets_the_mixins(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, mixins=("mixin",))

    assert kwargs_of(pipeline, "assert_user_instance_creation")["mixins"] == ("mixin",)


def test_without_mixins_the_creation_gets_unset(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class)

    assert kwargs_of(pipeline, "assert_user_instance_creation")["mixins"] is UNSET


def test_it_returns_the_instance_that_the_creation_gave(pipeline, area_class) -> None:
    pipeline.state["instance"] = "another-instance"

    assert assert_simple_object("the-subtests", area_class) == "another-instance"


def test_without_an_instance_it_returns_none_and_runs_no_later_stage(pipeline, area_class) -> None:
    pipeline.state["instance"] = None

    result = assert_simple_object(
        "the-subtests",
        area_class,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 5),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    )

    assert result is None
    assert stages(pipeline) == ["assert_class_inheritance", "assert_user_instance_creation"]


# The stages that a parameter switches on.
def test_a_value_change_is_tested_on_the_instance(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, test_value_change=12, deep_check=False)

    (name, args, kwargs), = [call for call in pipeline if call[0] == "assert_value_change"]
    assert args == ("the-subtests", "the-instance")
    assert kwargs == {"value": 12, "verbose": True, "intro": ""}


def test_the_upward_reactivity_is_tested_on_the_instance(pipeline, area_class) -> None:
    payload = InnerValue("width", 5)

    assert_simple_object("the-subtests", area_class, test_reactivity_up=payload, deep_check=False)

    (name, args, kwargs), = [call for call in pipeline if call[0] == "assert_reactivity_upward"]
    assert args == ("the-subtests", "the-instance")
    assert kwargs == {"new_value": payload, "verbose": True, "verbose_value_change": True, "intro": ""}


def test_the_downward_reactivity_is_tested_on_the_instance(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, test_reactivity_down=24, deep_check=False)

    (name, args, kwargs), = [call for call in pipeline if call[0] == "assert_reactivity_downward"]
    assert args == ("the-subtests", "the-instance")
    assert kwargs == {"new_value": 24, "verbose": True, "verbose_value_change": True, "intro": ""}


def test_the_mutability_is_tested_on_the_class(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, test_mutability=18, deep_check=False)

    (name, args, kwargs), = [call for call in pipeline if call[0] == "assert_mutable_behavior"]
    assert args == ("the-subtests", area_class)
    assert kwargs == {"new_value": 18, "verbose": True, "verbose_value_change": True, "intro": ""}


def test_the_immutability_is_tested_on_the_class(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, test_immutability=9, deep_check=False)

    (name, args, kwargs), = [call for call in pipeline if call[0] == "assert_immutable_behavior"]
    assert args == ("the-subtests", area_class)
    assert kwargs == {"new_value": 9, "verbose": True, "intro": ""}


def test_the_stages_of_the_parameters_run_in_a_fixed_order(pipeline, area_class) -> None:
    assert_simple_object(
        "the-subtests",
        area_class,
        test_immutability=9,
        test_mutability=18,
        test_reactivity_down=24,
        test_reactivity_up=InnerValue("width", 5),
        test_value_change=12,
        deep_check=False,
    )

    assert stages(pipeline) == [
        "assert_class_inheritance",
        "assert_user_instance_creation",
        "assert_value_change",
        "assert_reactivity_upward",
        "assert_reactivity_downward",
        "assert_mutable_behavior",
        "assert_immutable_behavior",
    ]


def test_a_value_that_is_none_is_a_value_and_switches_the_stage_on(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, test_value_change=None, deep_check=False)

    assert "assert_value_change" in stages(pipeline)


# Only the first stage that changes a value reports the change in detail.
GIVEN = [
    # (the parameters that are given, whether the nested value change of each stage is verbose)
    pytest.param({"up"}, {"up": True}, id="up"),
    pytest.param({"change", "up"}, {"up": False}, id="change+up"),
    pytest.param({"down"}, {"down": True}, id="down"),
    pytest.param({"up", "down"}, {"up": True, "down": False}, id="up+down"),
    pytest.param({"change", "down"}, {"down": False}, id="change+down"),
    pytest.param({"mutable"}, {"mutable": True}, id="mutable"),
    pytest.param({"up", "mutable"}, {"up": True, "mutable": False}, id="up+mutable"),
    pytest.param({"down", "mutable"}, {"down": True, "mutable": False}, id="down+mutable"),
    pytest.param({"change", "mutable"}, {"mutable": False}, id="change+mutable"),
    pytest.param({"up", "down", "mutable"}, {"up": True, "down": False, "mutable": False}, id="up+down+mutable"),
    pytest.param({"change", "up", "down", "mutable"}, {"up": False, "down": False, "mutable": False}, id="all"),
]

PARAMETER = {
    "change": ("test_value_change", 12),
    "up": ("test_reactivity_up", InnerValue("width", 5)),
    "down": ("test_reactivity_down", 24),
    "mutable": ("test_mutability", 18),
}
STAGE = {
    "up": "assert_reactivity_upward",
    "down": "assert_reactivity_downward",
    "mutable": "assert_mutable_behavior",
}


@pytest.mark.parametrize(("given", "expected"), GIVEN)
def test_only_the_first_value_change_is_reported_in_detail(pipeline, area_class, given, expected) -> None:
    parameters = dict(PARAMETER[name] for name in given)

    assert_simple_object("the-subtests", area_class, deep_check=False, **parameters)

    for name, verbose in expected.items():
        assert kwargs_of(pipeline, STAGE[name])["verbose_value_change"] is verbose


@pytest.mark.parametrize("size", [1, 2, 3, 4])
def test_no_two_stages_record_subtests_of_the_same_name(recorder, area_class, size) -> None:
    for names in itertools.combinations(PARAMETER, size):
        local = type(recorder)()

        assert_simple_object(local, area_class, deep_check=False, **dict(PARAMETER[name] for name in names))

        assert local.failed == {}, names
        assert len(local.passed) == len(set(local.passed)), names


def test_an_inner_value_of_the_value_change_is_resolved_and_tested_on_the_inner_instance(pipeline, area_class, monkeypatch) -> None:
    monkeypatch.setattr(master, "resolve_inner_target", lambda *args, **kwargs: pipeline.append(("resolve", args, kwargs)) or ("inner", 5))
    payload = InnerValue("width", 5)

    assert_simple_object("the-subtests", area_class, test_value_change=payload, deep_check=False)

    resolve = next(item for item in pipeline if item[0] == "resolve")
    assert resolve[1] == ("the-subtests", "the-instance", payload)
    assert resolve[2] == {"name": "test_value_change::resolve_inner", "verbose": True}
    _, args, kwargs = next(item for item in pipeline if item[0] == "assert_value_change")
    assert args == ("the-subtests", "inner")
    assert kwargs["value"] == 5


def test_a_path_that_leads_nowhere_runs_no_value_change(pipeline, area_class, monkeypatch) -> None:
    monkeypatch.setattr(master, "resolve_inner_target", lambda *args, **kwargs: None)

    assert_simple_object("the-subtests", area_class, test_value_change=InnerValue("nowhere", 5), deep_check=False)

    assert "assert_value_change" not in stages(pipeline)


def test_a_plain_value_is_not_resolved(pipeline, area_class, monkeypatch) -> None:
    monkeypatch.setattr(master, "resolve_inner_target", lambda *args, **kwargs: pytest.fail("a plain value has no path"))

    assert_simple_object("the-subtests", area_class, test_value_change=12, deep_check=False)

    assert kwargs_of(pipeline, "assert_value_change")["value"] == 12


def test_the_intro_goes_into_the_name_of_the_resolving(pipeline, area_class, monkeypatch) -> None:
    names = []
    monkeypatch.setattr(master, "resolve_inner_target", lambda *args, name, **kwargs: names.append(name) or None)

    assert_simple_object("the-subtests", area_class, test_value_change=InnerValue("width", 5), intro="case: ", deep_check=False)

    assert names == ["case: test_value_change::resolve_inner"]


def test_an_inner_value_of_the_value_change_changes_the_inner_instance(recorder, area_class) -> None:
    instance = assert_simple_object(recorder, area_class, test_value_change=InnerValue("width", 5), deep_check=False)

    assert recorder.failed == {}
    assert (instance.width, instance.value) == (5, 15)


def test_a_path_that_leads_nowhere_in_the_value_change_is_a_failed_check(recorder, area_class) -> None:
    assert_simple_object(recorder, area_class, test_value_change=InnerValue("nowhere", 5), deep_check=False)

    assert recorder.failed == {"test_value_change::resolve_inner": "Path 'nowhere' does not lead to an inner instance of 'Area'."}
    assert not any("assert_value_change" in name for name in recorder.passed)


def test_the_first_value_change_is_verbose_when_nothing_came_before(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, test_value_change=12, deep_check=False)

    assert kwargs_of(pipeline, "assert_value_change")["verbose"] is True


# The deep stages.
def test_without_the_deep_check_only_the_shallow_stages_and_the_parameters_run(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class, deep_check=False)

    assert stages(pipeline) == ["assert_class_inheritance", "assert_user_instance_creation"]


def test_a_rule_written_in_the_class_gets_its_own_stage(pipeline, width_class) -> None:
    with_rule = create_simple_object("Counted", default=2, value_type=int, validate=lambda value: value >= 0)

    assert_simple_object("the-subtests", with_rule)

    assert "assert_validate_method" in stages(pipeline)


def test_a_class_without_its_own_rule_gets_no_stage_for_it(pipeline, area_class, width_class) -> None:
    assert_simple_object("the-subtests", area_class)
    assert_simple_object("the-subtests", width_class)

    assert "assert_validate_method" not in stages(pipeline)


def test_a_composite_gets_the_stage_of_its_logic(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class)

    assert "assert_calculate_value_method" in stages(pipeline)


def test_a_constant_gets_no_stage_of_a_logic(pipeline, width_class) -> None:
    assert_simple_object("the-subtests", width_class)

    assert stages(pipeline) == ["assert_class_inheritance", "assert_user_instance_creation", "assert_instance_creation"]


def test_a_class_that_only_inherits_its_logic_gets_no_stage_of_a_logic(pipeline, area_class) -> None:
    child = type("Child", (area_class,), {})

    assert_simple_object("the-subtests", child)

    assert "assert_calculate_value_method" not in stages(pipeline)
    assert "assert_decompose_value_method" not in stages(pipeline)


def test_a_composite_that_can_decompose_gets_the_stage_of_its_decompose(pipeline, area_class) -> None:
    assert_simple_object("the-subtests", area_class)

    assert "assert_decompose_value_method" in stages(pipeline)


def test_a_composite_without_decompose_gets_no_stage_of_it(pipeline, plain_class) -> None:
    assert_simple_object("the-subtests", plain_class)

    assert "assert_decompose_value_method" not in stages(pipeline)


def test_a_composite_with_a_decompose_that_cannot_decompose_gets_no_stage_of_it(pipeline, plain_class, depth_class) -> None:
    outer = create_simple_object(
        "Outer",
        inners=(plain_class, depth_class),
        value_type=int,
        logic=lambda plain, depth: plain * depth,
        decompose=lambda value: (value // 2, 2),
    )

    assert_simple_object("the-subtests", outer)

    assert "_decompose" in outer.__dict__
    assert "assert_decompose_value_method" not in stages(pipeline)


# The whole pipeline, with nothing replaced.
def test_a_correct_composite_passes_everything(recorder, area_class) -> None:
    instance = assert_simple_object(
        recorder,
        area_class,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 10),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    )

    assert recorder.failed == {}
    assert type(instance).__name__ == "AreaInstance"
    assert instance.value == 24


def test_a_correct_constant_passes_everything(recorder, width_class) -> None:
    instance = assert_simple_object(recorder, width_class, test_value_change=5, test_mutability=7, test_immutability=9)

    assert recorder.failed == {}
    assert instance.value == 5


def test_a_correct_class_with_a_rule_passes_everything(recorder) -> None:
    with_rule = create_simple_object("Counted", default=2, value_type=int, validate=lambda value: value >= 0)

    assert_simple_object(recorder, with_rule)

    assert recorder.failed == {}
    assert any("validate" in name for name in recorder.passed)


def test_a_failure_of_a_stage_is_reported(recorder, area_class) -> None:
    assert_simple_object(recorder, area_class, test_reactivity_down=24, test_reactivity_up=InnerValue("width", 2))

    assert any("composite_changed" in name for name in recorder.failed)


def test_a_class_that_is_not_a_simple_class_gives_no_instance(recorder) -> None:
    impostor = type("Impostor", (), {"_inners": ()})

    assert assert_simple_object(recorder, impostor) is None
    assert recorder.failed


def test_with_the_real_subtests_a_correct_class_passes(subtests, area_class, width_class) -> None:
    assert_simple_object(
        subtests,
        area_class,
        test_value_change=12,
        test_reactivity_up=InnerValue("width", 10),
        test_reactivity_down=24,
        test_mutability=18,
        test_immutability=9,
    )
    assert_simple_object(subtests, width_class, test_value_change=5)
