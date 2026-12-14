import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.default._validations import validate_default_is_defined
from simplibs.exception.testing import assert_exception_function
from simplibs.sentinels import UNSET

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "default_value",
    [UNSET],
    ids=["unset"],
)
def test_validate_default_is_defined_contract(subtests, default_value) -> None:
    owner = OWNER
    class_name = "Price"
    attribute_name = "_default"
    context = f"Metadata validation for: {class_name}.{attribute_name}"

    exc = assert_exception_function(
        subtests,
        validate_default_is_defined,
        invalid_params=(default_value, owner),
        valid_params=(0, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_DEFAULT_NOT_DEFINED_ERROR",
        label="_default",
        problem="The '_default' attribute is missing.",
        expected="A concrete default value.",
        how_to_fix=(
            "Define '_default' inside the class body.",
            "Constants must always declare a default value.",
        ),
        context=context,
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
