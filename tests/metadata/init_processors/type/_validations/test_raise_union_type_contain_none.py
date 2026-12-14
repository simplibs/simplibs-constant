import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.type._validations import raise_union_type_contain_none
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("class_name", ["Price", "Name"])
def test_raise_union_type_contain_none_contract(subtests, class_name) -> None:
    owner = type(class_name, (), {})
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
        raise_union_type_contain_none,
        invalid_params=(owner,),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR",
        label="_type",
        problem=f"The UnionType definition for class '{class_name}' contains NoneType.",
        expected="A UnionType without NoneType or literal None.",
        how_to_fix=(
            "Remove NoneType or literal None from the union expression.",
            "Use only real, concrete types in the union.",
        ) + acceptable_definitions,
        context=context,
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
