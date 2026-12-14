import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.classmethod._validations import validate_method_is_callable
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")


@pytest.mark.parametrize(
    "raw_method",
    [5, "text", None, [print]],
    ids=["number", "text", "none", "list"],
)
def test_validate_method_is_callable_contract(subtests, raw_method) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_method_is_callable,
        invalid_params=(raw_method, EXCEPTION_INFO, STRUCTURE),
        valid_params=(print, EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_NOT_CALLABLE_ERROR",
        label=method_name,
        value=raw_method,
        problem=f"'{class_name}.{method_name}' is not callable.",
        expected="A callable classmethod.",
        how_to_fix=(
            f"Ensure '{method_name}' is defined as a function.",
            "Verify it was not overwritten by a data attribute.",
        ) + expected_structure,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
