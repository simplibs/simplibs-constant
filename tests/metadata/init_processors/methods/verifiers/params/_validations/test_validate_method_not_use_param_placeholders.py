import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.params._validations import validate_method_not_use_param_placeholders
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")


@pytest.mark.parametrize(
    "has_varargs, has_varkwargs, joined",
    [(True, False, "*args"), (False, True, "**kwargs"), (True, True, "*args, **kwargs")],
    ids=["varargs", "varkwargs", "both"],
)
def test_validate_method_not_use_param_placeholders_contract(subtests, has_varargs, has_varkwargs, joined) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_method_not_use_param_placeholders,
        invalid_params=(has_varargs, has_varkwargs, EXCEPTION_INFO, STRUCTURE),
        valid_params=(False, False, EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR",
        label=method_name,
        value=joined,
        problem=f"'{class_name}.{method_name}' uses prohibited placeholders: {joined}.",
        expected="Explicitly named parameters.",
        how_to_fix=(
            f"Remove '{joined}' from the method signature.",
            "Declare each parameter explicitly by its exact semantic name.",
        ) + expected_structure,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
