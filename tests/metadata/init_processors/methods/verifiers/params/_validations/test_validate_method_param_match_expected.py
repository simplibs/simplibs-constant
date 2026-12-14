import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.params._validations import validate_method_param_match_expected
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")
EXPECTED_PARAMS = ("cls", "value", "return_bool")


@pytest.mark.parametrize(
    "method_params",
    [("cls", "val", "return_bool"), ("value", "cls", "return_bool"), ("cls",), ()],
    ids=["name", "order", "short", "empty"],
)
def test_validate_method_param_match_expected_contract(subtests, method_params) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_method_param_match_expected,
        invalid_params=(method_params, EXPECTED_PARAMS, EXCEPTION_INFO, STRUCTURE),
        valid_params=(EXPECTED_PARAMS, EXPECTED_PARAMS, EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_PARAMS_MISMATCH_ERROR",
        label=method_name,
        value=method_params,
        problem="Parameter names or their order do not match the expected signature.",
        expected=repr(EXPECTED_PARAMS),
        how_to_fix=(
            "Adjust the method signature to match the expected parameter layout.",
            "The first parameter must always be 'cls'.",
            "All other parameters must match the names in the expected structure below.",
        ) + expected_structure,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
