import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.calculation._validations import raise_method_raised_exceptions
from simplibs.exception.testing import assert_exception_function


def rule(cls, value):
    return value


@pytest.mark.parametrize(
    "intercepted_exception",
    [ValueError("bad value"), KeyError("k"), ZeroDivisionError("division")],
    ids=["value-error", "key-error", "zero-division"],
)
def test_raise_method_raised_exceptions_contract(subtests, intercepted_exception) -> None:
    owner = type("Price", (), {"_validate": classmethod(rule)})
    method_name, context = "_validate", "Metadata validation for: Price._validate"

    exc = assert_exception_function(
        subtests,
        raise_method_raised_exceptions,
        invalid_params=(intercepted_exception, owner, method_name),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_DRY_RUN_RAISED_ERROR",
        label=method_name,
        expected="Method execution without raising exceptions.",
        problem="An unexpected error occurred during dry-run execution.",
        context=context,
        how_to_fix=(
            f"Inspect the internal logic of '{method_name}'.",
            "Verify correct handling of default values and input parameters.",
            "See the intercepted exception below for the exact root cause.",
        ),
        exception=intercepted_exception,
        verbose=False,
    )

    assert isinstance(exc, type(intercepted_exception))
