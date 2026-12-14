import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import validate_type_is_not_empty
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "processed_type",
    [0, "", (), [], None],
    ids=["zero", "empty-text", "empty-tuple", "empty-list", "none"],
)
def test_validate_type_is_not_empty_contract(subtests, processed_type) -> None:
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
        validate_type_is_not_empty,
        invalid_params=(processed_type, owner),
        valid_params=(int, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_IS_EMPTY_ERROR",
        label="_type",
        value=processed_type,
        problem="The '_type' attribute evaluates to an empty value.",
        expected="A non-empty type, UnionType, or tuple of types.",
        how_to_fix=(
            "Define '_type' as a real type or a non-empty collection of types.",
            "Empty definitions cannot be validated or mapped.",
            "Update '_type' to reflect the actual allowed value structure.",
        ) + acceptable_definitions,
        context=context,
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
