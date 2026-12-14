import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.defaults._validations import validate_args_default_is_allowed
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")
EXPECTED_BY_NAME = {"known": 1}


@pytest.mark.parametrize(
    "param_name, value",
    [("extra", 1), ("other", None), ("third", "x")],
    ids=["number", "none", "text"],
)
def test_validate_args_default_is_allowed_contract(subtests, param_name, value) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_args_default_is_allowed,
        invalid_params=(param_name, value, EXPECTED_BY_NAME, EXCEPTION_INFO, STRUCTURE),
        valid_params=("known", 1, EXPECTED_BY_NAME, EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR",
        label=param_name,
        value=value,
        problem=f"Parameter '{param_name}' has a default value, but its contract has none.",
        expected="No default value.",
        how_to_fix=(

        ) + expected_structure,
        context=context,
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
