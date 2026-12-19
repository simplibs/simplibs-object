import pytest

from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.testing.tools._validations import raise_instance_not_writable


def test_it_raises_the_card_that_names_the_class(width_class) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        raise_instance_not_writable(width_class())

    assert caught.value.error_name == "OBJECT_RANDOMIZE_INSTANCE_NOT_WRITABLE_ERROR"
    assert "'Width'" in caught.value.problem


def test_it_is_catchable_as_a_value_error(width_class) -> None:
    with pytest.raises(ValueError):
        raise_instance_not_writable(width_class())
