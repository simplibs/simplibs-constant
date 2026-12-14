import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.classmethod._validations import validate_method_is_classmethod
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")


@pytest.mark.parametrize(
    "raw_method",
    [print, staticmethod(print), 5, lambda cls: None],
    ids=["builtin", "staticmethod", "number", "lambda"],
)
def test_validate_method_is_classmethod_contract(subtests, raw_method) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_method_is_classmethod,
        invalid_params=(raw_method, EXCEPTION_INFO, STRUCTURE),
        valid_params=(classmethod(print), EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR",
        label=method_name,
        value=raw_method,
        problem=f"'{class_name}.{method_name}' is not a classmethod.",
        expected="A method decorated with '@classmethod'.",
        how_to_fix=(
            f"Add '@classmethod' to '{method_name}'.",
            "Without this decorator, the system cannot bind the method correctly.",
        ) + expected_structure,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
