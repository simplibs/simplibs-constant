import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import validate_type_is_not_none
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "value_type",
    [None, type(None)],
    ids=["none", "none-type"],
)
def test_validate_type_is_not_none_contract(subtests, value_type) -> None:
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
        validate_type_is_not_none,
        invalid_params=(value_type, owner),
        valid_params=(int, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_IS_NONE_ERROR",
        label="_type",
        value=value_type,
        problem="The '_type' attribute is None or NoneType.",
        expected="A concrete type or a UnionType.",
        how_to_fix=(
            "Replace None or NoneType with a real type.",
            "A constant always holds a value, so the absence of a value cannot be its type.",
            "Neither literal None nor NoneType can serve as a type definition.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
