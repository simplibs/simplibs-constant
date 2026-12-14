import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.default._validations import validate_default_is_not_none
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "default_value",
    [None],
    ids=["none"],
)
def test_validate_default_is_not_none_contract(subtests, default_value) -> None:
    owner = OWNER
    class_name = "Price"
    attribute_name = "_default"
    context = f"Metadata validation for: {class_name}.{attribute_name}"

    exc = assert_exception_function(
        subtests,
        validate_default_is_not_none,
        invalid_params=(default_value, owner),
        valid_params=(0, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_DEFAULT_IS_NONE_ERROR",
        label="_default",
        value=default_value,
        problem="The '_default' attribute is None.",
        expected="A concrete default value, not None.",
        how_to_fix=(
            "Replace None with a real value of the declared type.",
            "A constant always holds a value, so None cannot be its default.",
        ),
        context=context,
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
