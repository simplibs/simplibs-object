import dataclasses
import sys

import pytest

from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.object.automate_creators.bulk import BulkCase
from simplibs.sentinels import UNSET

bulk_case_module = sys.modules["simplibs.object.automate_creators.bulk.BulkCase"]


def refused(call) -> str:
    with pytest.raises(SimpleDefinitionError) as caught:
        call()
    return caught.value.error_name


# What it is.
def test_it_is_a_dataclass_with_these_fields_and_defaults() -> None:
    fields = {field.name: field.default for field in dataclasses.fields(BulkCase)}

    assert list(fields) == [
        "class_name",
        "default",
        "inners",
        "value_type",
        "validate",
        "logic",
        "decompose",
        "return_instance",
        "mixins",
        "as_atom",
        "mutable",
    ]
    assert fields["class_name"] is dataclasses.MISSING
    assert fields["default"] is UNSET
    assert fields["inners"] is UNSET
    assert fields["value_type"] is UNSET
    assert fields["validate"] is UNSET
    assert fields["logic"] is UNSET
    assert fields["decompose"] is UNSET
    assert fields["return_instance"] is False
    assert fields["mixins"] == ()
    assert fields["as_atom"] is False
    assert fields["mutable"] is True


def test_the_name_has_no_default() -> None:
    with pytest.raises(TypeError):
        BulkCase()


def test_it_keeps_what_it_is_given() -> None:
    case = BulkCase("Width", default=2, value_type=int, return_instance=True, as_atom=True, mutable=False)

    assert (case.class_name, case.default, case.value_type) == ("Width", 2, int)
    assert (case.return_instance, case.as_atom, case.mutable) == (True, True, False)


# A constant: no inners.
def test_a_constant_is_valid_with_a_default() -> None:
    assert BulkCase("Width", default=2).default == 2


@pytest.mark.parametrize("default", [0, "", False], ids=["zero", "empty", "false"])
def test_a_falsy_default_is_still_a_default(default) -> None:
    assert BulkCase("Width", default=default).default == default


@pytest.mark.parametrize("default", [UNSET, None], ids=["UNSET", "None"])
def test_a_constant_without_a_default_is_refused(default) -> None:
    assert refused(lambda: BulkCase("Width", default=default)) == "CONSTANT_CREATOR_DEFAULT_MISSING_ERROR"


@pytest.mark.parametrize("name", ["", "  ", 5, None], ids=["empty", "spaces", "number", "none"])
def test_a_name_that_is_not_a_text_is_refused(name) -> None:
    assert refused(lambda: BulkCase(name, default=1)) == "CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR"


def test_a_constant_with_a_logic_is_refused() -> None:
    assert refused(lambda: BulkCase("Width", default=1, logic=lambda: 1)) == "OBJECT_CREATOR_CONSTANT_HAS_NOT_LOGIC_ERROR"


def test_a_constant_with_a_decompose_is_refused() -> None:
    assert refused(lambda: BulkCase("Width", default=1, decompose=lambda value: (value,))) == (
        "OBJECT_CREATOR_CONSTANT_HAS_NOT_DECOMPOSE_ERROR"
    )


# A composite: inners.
def test_a_composite_is_valid_with_inners_and_a_logic(width_class) -> None:
    assert BulkCase("Area", inners=(width_class,), logic=lambda width: width).inners == (width_class,)


def test_inners_set_to_none_are_a_composite_without_inners() -> None:
    assert refused(lambda: BulkCase("Area", inners=None, logic=lambda: 1)) == "OBJECT_CREATOR_COMPOSITE_HAS_INNERS_ERROR"


def test_a_composite_without_a_logic_is_refused(width_class) -> None:
    assert refused(lambda: BulkCase("Area", inners=(width_class,))) == "OBJECT_CREATOR_COMPOSITE_HAS_LOGIC_ERROR"


def test_a_composite_with_a_default_is_refused(width_class) -> None:
    call = lambda: BulkCase("Area", default=5, inners=(width_class,), logic=lambda width: width)

    assert refused(call) == "OBJECT_CREATOR_COMPOSITE_HAS_NOT_DEFAULT_ERROR"


# What it creates.
def test_it_creates_a_constant_class() -> None:
    result = BulkCase("Width", default=2).create_simple_object()

    assert isinstance(result, type)
    assert result.__name__ == "Width"
    assert result().value == 2


def test_it_creates_a_composite_class(width_class, height_class) -> None:
    case = BulkCase("Area", inners=(width_class, height_class), logic=lambda width, height: width * height)

    assert case.create_simple_object()().value == 6


def test_it_creates_an_instance_when_asked() -> None:
    assert BulkCase("Width", default=2, return_instance=True).create_simple_object().value == 2


def test_it_hands_every_field_to_the_creator(monkeypatch, width_class) -> None:
    received: list[dict] = []
    monkeypatch.setattr(bulk_case_module, "create_simple_object", lambda **kwargs: received.append(kwargs) or "made")
    logic = lambda width: width
    validate = lambda value: True
    decompose = lambda value: (value,)
    mixins = ("mixin",)
    case = BulkCase(
        "Area",
        inners=(width_class,),
        value_type=int,
        validate=validate,
        logic=logic,
        decompose=decompose,
        return_instance=True,
        mixins=mixins,
        as_atom=True,
        mutable=False,
    )

    assert case.create_simple_object() == "made"
    assert received == [
        {
            "class_name": "Area",
            "default": UNSET,
            "inners": (width_class,),
            "value_type": int,
            "validate": validate,
            "logic": logic,
            "decompose": decompose,
            "return_instance": True,
            "mixins": mixins,
            "as_atom": True,
            "mutable": False,
        }
    ]
