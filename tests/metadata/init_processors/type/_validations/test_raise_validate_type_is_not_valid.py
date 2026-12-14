import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import raise_validate_type_is_not_valid
from simplibs.exception.testing import assert_exception_function

OWNER = type("Price", (), {})


@pytest.mark.parametrize(
    "value_type",
    ["int", 5, [int], (int, "x"), list[int]],
    ids=["text", "number", "list", "tuple-with-text", "generic-alias"],
)
def test_raise_validate_type_is_not_valid_contract(subtests, value_type) -> None:
    owner = OWNER
    class_name = "Price"
    class_parent = "SimpleConstant"
    attribute_name = "_type"
    context = f"Metadata validation for: {class_name}.{attribute_name}"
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
        raise_validate_type_is_not_valid,
        invalid_params=(value_type, owner),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_NOT_VALID_ERROR",
        label="_type",
        value=value_type,
        problem="The '_type' attribute contains an unrecognized value.",
        expected="A type, UnionType, or flat tuple of types.",
        how_to_fix=(
            "Replace the value with a real type or a tuple of types.",
            "Do not use strings, instances, or nested containers.",
            "Ensure the definition matches the actual value structure.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
