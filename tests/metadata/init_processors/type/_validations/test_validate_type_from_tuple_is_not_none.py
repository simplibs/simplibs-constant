import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import validate_type_from_tuple_is_not_none
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "inner_type",
    [None, type(None)],
    ids=["none", "none-type"],
)
def test_validate_type_from_tuple_is_not_none_contract(subtests, inner_type) -> None:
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
        validate_type_from_tuple_is_not_none,
        invalid_params=(inner_type, (int, inner_type), owner),
        valid_params=(int, (int, str), owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR",
        label="_type",
        value=(int, inner_type),
        problem="The '_type' tuple contains None or NoneType.",
        expected="A real type or class reference.",
        how_to_fix=(
            "Remove None or NoneType from the tuple.",
            "A constant always holds a value, so the absence of a value cannot be one of its types.",
            "Use only real, concrete types in the tuple.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
