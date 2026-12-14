import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods import validate_type


class Age(SimpleConstant):
    _type = int
    _default = 5


class Name(SimpleConstant):
    _type = str | bytes
    _default = "x"


@pytest.mark.parametrize(("cls", "value"), [(Age, 1), (Age, True), (Name, "a"), (Name, b"a")], ids=["int", "bool-is-an-int", "union-str", "union-bytes"])
def test_a_value_of_the_declared_type_is_accepted(cls, value) -> None:
    assert validate_type(cls, value) is True
    assert validate_type(cls, value, return_bool=True) is True


@pytest.mark.parametrize(("cls", "value"), [(Age, "1"), (Age, 1.5), (Age, None), (Name, 5), (Name, ["a"])], ids=["text", "float", "none", "number", "list"])
def test_a_value_of_another_type_is_refused_with_the_type_error(cls, value) -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        validate_type(cls, value)

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"
    assert isinstance(caught.value, TypeError)


@pytest.mark.parametrize("value", ["1", 1.5, None])
def test_a_value_of_another_type_gives_false_when_a_bool_is_asked_for(value) -> None:
    assert validate_type(Age, value, return_bool=True) is False
