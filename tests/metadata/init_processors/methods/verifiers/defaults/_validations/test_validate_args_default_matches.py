import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.defaults._validations import validate_args_default_matches
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")


@pytest.mark.parametrize(
    "value, expected_value",
    [(2, 1), ("x", 1), (None, False)],
    ids=["number", "text", "none"],
)
def test_validate_args_default_matches_contract(subtests, value, expected_value) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE
    param_name = "name"
    expected_by_name = {"name": expected_value}

    exc = assert_exception_function(
        subtests,
        validate_args_default_matches,
        invalid_params=("name", value, expected_by_name, EXCEPTION_INFO, STRUCTURE),
        valid_params=("name", expected_value, expected_by_name, EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR",
        label=param_name,
        value=value,
        problem=f"Parameter '{param_name}' has an incorrect default value.",
        expected=repr(expected_value),
        how_to_fix=(
            f"Set the default value of '{param_name}' to '{expected_value}'.",
            "Or remove the default entirely; the framework will inject it automatically.",
        ) + expected_structure,
        context=context,
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
