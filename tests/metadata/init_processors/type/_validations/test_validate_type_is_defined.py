import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import validate_type_is_defined
from simplibs.exception.testing import assert_exception_function
from simplibs.sentinels import UNSET

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "attribute_value",
    [UNSET],
    ids=["unset"],
)
def test_validate_type_is_defined_contract(subtests, attribute_value) -> None:
    owner = OWNER
    class_name = "Price"
    attribute_name = "_type"
    context = f"Metadata validation for: {class_name}.{attribute_name}"
    class_parent = "SimpleConstant"
    acceptable_definitions = (
        "Acceptable definitions:",
        f"class {class_name}({class_parent}):",
        f"    {attribute_name} = int",
        f"    {attribute_name} = int | str",
        f"    {attribute_name} = (int, str)",
        "    ...",
    )

    exc = assert_exception_function(
        subtests,
        validate_type_is_defined,
        invalid_params=(attribute_value, owner),
        valid_params=(int, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_NOT_DEFINED_ERROR",
        label="_type",
        problem=f"The class '{class_name}' does not define the required '_type' attribute.",
        expected="A concrete type definition.",
        how_to_fix=(
            f"Define '_type' inside class '{class_name}'.",
            "The type must match the value structure represented by the class.",
        ) + acceptable_definitions,
        context=context,
        exception=AttributeError,
        verbose=False,
    )

    assert isinstance(exc, AttributeError)
