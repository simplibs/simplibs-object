import typing

from simplibs.object.protocols.methods import LogicSignature, P, R


def test_p_is_the_parameter_specification_of_the_logic() -> None:
    assert isinstance(P, typing.ParamSpec)
    assert P.__name__ == "P"


def test_r_is_the_return_type_of_the_logic() -> None:
    assert isinstance(R, typing.TypeVar)
    assert R.__name__ == "R"


def test_it_is_a_protocol_with_the_two_parameters() -> None:
    assert LogicSignature.__bases__ == (typing.Protocol,)
    assert LogicSignature.__parameters__ == (P, R)


def test_it_declares_the_logic_as_a_classmethod() -> None:
    assert isinstance(vars(LogicSignature)["_logic"], classmethod)


def test_it_can_be_given_a_signature() -> None:
    signature = LogicSignature[[int, int], str]
    assert typing.get_origin(signature) is LogicSignature
