import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.params._validations import validate_method_has_exact_args_count
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")


@pytest.mark.parametrize(
    "actual_count",
    [3, 1, 0],
    ids=["more", "fewer", "none"],
)
def test_validate_method_has_exact_args_count_contract(subtests, actual_count) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_method_has_exact_args_count,
        invalid_params=(2, actual_count, EXCEPTION_INFO, STRUCTURE),
        valid_params=(2, 2, EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_ARGS_COUNT_ERROR",
        label=method_name,
        value=actual_count,
        problem="Incorrect number of positional arguments.",
        expected="2",
        how_to_fix=(
            "Ensure all required positional parameters are declared after 'cls'.",
            "Verify that the classmethod signature matches the expected framework definition.",
        ) + expected_structure,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
