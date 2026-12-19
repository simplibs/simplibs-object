import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.object.metadata.composite_class._tools._validations import raise_unknown_inner_name


def test_raise_unknown_inner_name() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        raise_unknown_inner_name(object(), "nope", ("low",))

    assert caught.value.error_name == "OBJECT_UNKNOWN_INNER_NAME_ERROR"
    assert isinstance(caught.value, KeyError)
