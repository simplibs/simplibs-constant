import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.automate_creators._validations import raise_creator_validate_not_valid
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("validate", [None, 5, lambda a, b: True], ids=["none", "number", "two-arguments"])
def test_raise_creator_validate_not_valid_contract(subtests, validate) -> None:
    exc = assert_exception_function(
        subtests,
        raise_creator_validate_not_valid,
        invalid_params=(validate, "Price"),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR",
        label="validate",
        value=validate,
        expected="A function with one positional argument, or a function '(cls, value, *, return_bool)'.",
        problem="The 'validate' argument of the constant 'Price' cannot be used as a rule.",
        context="Dynamic creator for the constant class 'Price'.",
        how_to_fix=(
            "Pass a callable that takes the value and returns True (or None) to accept it, False to reject it.",
            "Short form: any callable with one positional argument, e.g. 'lambda value: value > 0'.",
            "Full form: a function '(cls, value, *, return_bool)', as '_validate' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
