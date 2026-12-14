import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import validate_type_tuple_is_not_nested
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "inner_type",
    [(str,), (), (str, (float,))],
    ids=["one", "empty", "deep"],
)
def test_validate_type_tuple_is_not_nested_contract(subtests, inner_type) -> None:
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
        validate_type_tuple_is_not_nested,
        invalid_params=(inner_type, (int, inner_type), owner),
        valid_params=(str, (int, str), owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_TUPLE_NESTED_ERROR",
        label="_type",
        value=(int, inner_type),
        problem="The '_type' tuple contains a nested tuple.",
        expected="A flat tuple of types.",
        how_to_fix=(
            "Flatten the tuple into a single sequence.",
            "Nested tuples cannot be processed.",
            "Example: (int, (str, float)) → (int, str, float).",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
