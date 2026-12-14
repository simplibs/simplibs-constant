import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.calculation._validations import raise_method_return_invalid_outcome_type
from simplibs.exception.testing import assert_exception_function


def _validate(cls, value):
    return value


@pytest.mark.parametrize(
    ("method_name", "calculated_value", "expected_return_type", "expected_type_name", "hint"),
    [
        ("_validate", 5, bool | None, "bool | None", "OWN HINT"),
        ("_validate", "x", bool, "bool", "OWN HINT"),
        ("calculate", [1], int, "int", ""),
    ],
    ids=["validate-union", "validate-single", "other-method"],
)
def test_raise_method_return_invalid_outcome_type_contract(subtests, method_name, calculated_value, expected_return_type, expected_type_name, hint) -> None:
    owner = type("Price", (), {method_name: classmethod(_validate)})
    class_name, context = "Price", f"Metadata validation for: Price.{method_name}"
    calculated_type_name = type(calculated_value).__name__

    exc = assert_exception_function(
        subtests,
        raise_method_return_invalid_outcome_type,
        invalid_params=(calculated_value, expected_return_type, owner, method_name, hint),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_RETURN_TYPE_ERROR",
        label=method_name,
        value=calculated_value,
        expected=expected_type_name,
        problem=f"Method '{method_name}' returned an invalid type '{calculated_type_name}'.",
        context=context,
        how_to_fix=(
            "Inspect the method logic and ensure the returned value matches the expected type.",
            *((hint,) if hint else ()),
            f"Modify the method so that it returns an instance of '{expected_type_name}'.",
            "The return type is fixed by the contract of the method.",
            "Example:",
            "    @classmethod",
            f"    def {method_name}(cls, ...) -> {expected_type_name}:",
            f"        return ...  # Must be an instance of {expected_type_name}",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
