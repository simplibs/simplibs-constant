import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.defaults._validations import validate_args_defaults

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")
PARAMS = ("cls", "first", "second")


def bound(func):
    return classmethod(func).__get__(None, type("Price", (), {}))


def no_defaults(cls, first, second):
    return True


def both_defaults(cls, first=1, second=2):
    return True


def last_default(cls, first, second=2):
    return True


def changed_default(cls, first=1, second=3):
    return True


def run(func, defaults):
    return validate_args_defaults(defaults, PARAMS, 3, bound(func), EXCEPTION_INFO, STRUCTURE)


def test_a_method_without_defaults_passes() -> None:
    assert run(no_defaults, (1, 2)) is None
    assert run(no_defaults, ()) is None


def test_defaults_that_equal_the_expected_ones_pass() -> None:
    assert run(both_defaults, (1, 2)) is None


def test_a_default_on_the_last_parameter_only_is_matched_by_name() -> None:
    assert run(last_default, (1, 2)) is None


def test_a_default_with_another_value_is_refused_as_a_mismatch() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(changed_default, (1, 2))

    assert caught.value.error_name == "CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR"
    assert caught.value.value == 3
    assert caught.value.expected == "2"


def test_a_default_that_the_contract_does_not_have_is_refused_as_not_expected() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        run(last_default, ())

    assert caught.value.error_name == "CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR"
    assert caught.value.value == 2
