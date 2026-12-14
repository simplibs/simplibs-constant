import functools
import inspect

import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.automate_creators._helpers import process_validate


def full_rule(cls, value, *, return_bool=False):
    return value > 0


def one_argument(value):
    return value > 0


def process(validate):
    return process_validate(validate, "Price")


def test_a_function_in_the_full_form_is_returned_unchanged() -> None:
    assert process(full_rule) is full_rule


def test_a_lambda_is_wrapped_into_the_signature_of_the_rule() -> None:
    wrapped = process(lambda value: value > 0)

    assert wrapped.__name__ == "_validate"
    assert wrapped.__kwdefaults__ == {"return_bool": False}
    assert wrapped.__code__.co_varnames[:3] == ("cls", "value", "return_bool")


@pytest.mark.parametrize(
    "validate",
    [one_argument, functools.partial(lambda base, value: value > base, 0), str.isdigit, len],
    ids=["named-function", "partial", "builtin-method", "builtin-function"],
)
def test_any_callable_with_one_positional_argument_is_wrapped_like_a_lambda(validate) -> None:
    wrapped = process(validate)

    assert wrapped.__name__ == "_validate"
    assert wrapped.__wrapped__ is validate


@pytest.mark.parametrize(("value", "result"), [(5, True), (-1, False)], ids=["positive", "negative"])
def test_the_wrapped_rule_gets_only_the_value_and_gives_its_result(value, result) -> None:
    wrapped = process(one_argument)

    assert wrapped(object(), value) is result


def test_the_wrapped_rule_ignores_the_class_and_the_flag() -> None:
    received = []
    wrapped = process(lambda value: received.append(value))

    wrapped("a class", 7, return_bool=True)

    assert received == [7]


@pytest.mark.parametrize(
    "validate",
    [None, 5, "text", lambda a, b: True, lambda: True, lambda cls, value, flag: True, functools.partial(full_rule, 1, 2)],
    ids=["none", "number", "text", "two-arguments", "no-argument", "three-positional", "partial-without-room"],
)
def test_anything_else_is_refused_with_the_card_of_the_creator(validate) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process(validate)

    assert caught.value.error_name == "CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR"
    assert isinstance(caught.value, TypeError)
    assert "Price" in caught.value.problem


def test_a_callable_without_a_signature_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process(dict)

    assert caught.value.error_name == "CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR"


def test_a_plain_function_is_not_inspected() -> None:
    original = inspect.signature
    inspect.signature = lambda *args, **kwargs: pytest.fail("inspect.signature was called")
    try:
        process(one_argument)
        process(full_rule)
    finally:
        inspect.signature = original
