import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.automate_creators._validations import validate_class_name_is_str
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize(
    "class_name",
    [5, None, "", "   ", ["Price"], b"Price"],
    ids=["number", "none", "empty", "blank", "list", "bytes"],
)
def test_validate_class_name_is_str_contract(subtests, class_name) -> None:
    exc = assert_exception_function(
        subtests,
        validate_class_name_is_str,
        invalid_params=(class_name,),
        valid_params=("Price",),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR",
        label="class_name",
        expected="A non-empty string for the class name.",
        value=class_name,
        problem=f"Provided class name must be a non-empty string. Received type '{type(class_name).__name__}'.",
        context="Attempted to dynamically generate a class blueprint, but 'class_name' validation failed.",
        how_to_fix=(
            "Pass a valid string for 'class_name', e.g. class_name='MyCustomConstant'.",
            "Ensure class_name is not empty or whitespace-only.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
