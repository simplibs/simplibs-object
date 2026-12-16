import functools
import operator

import pytest

from simplibs.object.automate_creators._helpers import read_callable_form


def values_only(a, b):
    return a + b


def with_class(cls, a, b):
    return a + b


def with_class_and_default(cls, a, b=3):
    return a + b


def with_class_and_variadic(cls, *args):
    return args


def with_positional_only_class(cls, /, a, b):
    return a + b


def with_keyword_only_class(*, cls, a, b):
    return a + b


def with_default(a, b=1):
    return a + b


def with_extra_default(a, b, c=3):
    return a + b


def with_variadic(*args):
    return args


def with_keyword_only_default(a, b, *, c=1):
    return a + b


def with_keyword_only_required(a, b, *, c):
    return a + b


def one_parameter(a):
    return a


def three_parameters(a, b, c):
    return a + b


def class_and_one(cls, a):
    return a


def only_class(cls):
    return None


class Callable:
    def __call__(self, a, b):
        return a + b

    def method(self, a, b):
        return a + b

    def method_with_class(self, cls, a, b):
        return a + b


def with_variadic_named_cls(*cls):
    return cls


def with_keyword_variadic_named_cls(**cls):
    return cls


class SignatureRaisesValueError:
    @property
    def __signature__(self):
        raise ValueError("no signature")

    def __call__(self, a, b):
        return a + b


class SignatureRaisesTypeError:
    @property
    def __signature__(self):
        raise TypeError("no signature")

    def __call__(self, a, b):
        return a + b


FORMS = [
    pytest.param(values_only, "short", id="function-values-only"),
    pytest.param(lambda a, b: a + b, "short", id="lambda-values-only"),
    pytest.param(with_class, "full", id="function-with-class"),
    pytest.param(lambda cls, a, b: a + b, "full", id="lambda-with-class"),
    pytest.param(with_class_and_default, "full", id="class-wins-over-a-default"),
    pytest.param(with_class_and_variadic, "full", id="class-and-variadic"),
    pytest.param(with_positional_only_class, "full", id="positional-only-class"),
    pytest.param(with_keyword_only_class, None, id="keyword-only-class"),
    pytest.param(with_default, "short", id="default-fills-the-rest"),
    pytest.param(with_extra_default, "short", id="extra-parameter-with-default"),
    pytest.param(with_variadic, "short", id="variadic"),
    pytest.param(with_keyword_only_default, "short", id="keyword-only-with-default"),
    pytest.param(with_keyword_only_required, None, id="keyword-only-required"),
    pytest.param(one_parameter, None, id="too-few"),
    pytest.param(three_parameters, None, id="too-many-without-class"),
    pytest.param(class_and_one, "short", id="first-named-cls-but-too-short-for-the-full-form"),
    pytest.param(only_class, None, id="only-the-class"),
    pytest.param(operator.mul, "short", id="builtin"),
    pytest.param(functools.partial(three_parameters, 1), "short", id="partial"),
    pytest.param(Callable(), "short", id="object-with-call"),
    pytest.param(Callable().method, "short", id="bound-method"),
    pytest.param(Callable().method_with_class, None, id="bound-method-is-never-the-full-form"),
    pytest.param(5, None, id="number"),
    pytest.param("a + b", None, id="text"),
    pytest.param(None, None, id="none"),
    pytest.param(SignatureRaisesValueError(), None, id="signature-raises-value-error"),
    pytest.param(SignatureRaisesTypeError(), None, id="signature-raises-type-error"),
    pytest.param(with_variadic_named_cls, "short", id="variadic-named-cls-is-not-the-class"),
    pytest.param(with_keyword_variadic_named_cls, None, id="keyword-variadic-named-cls-is-not-the-class"),
]


@pytest.mark.parametrize(("function", "expected"), FORMS)
def test_the_form_is_read_from_the_signature_for_two_values(function, expected) -> None:
    assert read_callable_form(function, 2) == expected


@pytest.mark.parametrize(
    ("function", "short_count", "expected"),
    [
        (lambda: 7, 0, "short"),
        (lambda cls: 7, 0, "full"),
        (len, 1, "short"),
        (len, 2, None),
        (lambda value: value, 1, "short"),
        (lambda cls, value: value, 1, "full"),
        (lambda value, other: value, 1, None),
    ],
    ids=["no-values", "only-the-class", "builtin-one", "builtin-two", "one-short", "one-full", "one-too-many"],
)
def test_the_count_of_the_short_form_decides(function, short_count, expected) -> None:
    assert read_callable_form(function, short_count) == expected
