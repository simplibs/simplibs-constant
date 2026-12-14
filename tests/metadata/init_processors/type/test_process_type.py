import sys
import typing
from types import NoneType

import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.sentinels import UNSET
from simplibs.constant.metadata.init_processors.type import process_type

class NOT_RUNTIME_PROTOCOL(typing.Protocol):
    def run(self): ...


class A_TYPED_DICT(typing.TypedDict):
    key: int


class RUNTIME_PROTOCOL(typing.Protocol):
    def run(self): ...


RUNTIME_PROTOCOL = typing.runtime_checkable(RUNTIME_PROTOCOL)

ACCEPTED = [
    (int, int, "int"),
    (str, str, "str"),
    (list, list, "list"),
    (int | str, int | str, "int | str"),
    (str | bytes | int, str | bytes | int, "str | bytes | int"),
    (typing.Union[int, str], int | str, "int | str"),
    (typing.Union[int, str, bytes], int | str | bytes, "int | str | bytes"),
    (object, object, "object"),
    (RUNTIME_PROTOCOL, RUNTIME_PROTOCOL, "RUNTIME_PROTOCOL"),
    ((int,), int, "int"),
    ((int, str), int | str, "int | str"),
    ((int, float, str), int | float | str, "int | float | str"),
]
ACCEPTED_IDS = ["int", "str", "list", "union", "union-of-three", "typing-union", "typing-union-of-three", "object", "runtime-protocol", "tuple-of-one", "tuple-of-two", "tuple-of-three"]

REFUSED = [
    (UNSET, "CONSTANT_TYPE_NOT_DEFINED_ERROR"),
    (None, "CONSTANT_TYPE_IS_NONE_ERROR"),
    (NoneType, "CONSTANT_TYPE_IS_NONE_ERROR"),
    (0, "CONSTANT_TYPE_IS_EMPTY_ERROR"),
    ("", "CONSTANT_TYPE_IS_EMPTY_ERROR"),
    ((), "CONSTANT_TYPE_IS_EMPTY_ERROR"),
    ([], "CONSTANT_TYPE_IS_EMPTY_ERROR"),
    (int | None, "CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR"),
    (None | str, "CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR"),
    ((int, None), "CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR"),
    ((int, NoneType), "CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR"),
    ((int, (str,)), "CONSTANT_TYPE_TUPLE_NESTED_ERROR"),
    ((int, "text"), "CONSTANT_TYPE_NOT_VALID_ERROR"),
    ((int, list[int]), "CONSTANT_TYPE_NOT_VALID_ERROR"),
    ("int", "CONSTANT_TYPE_NOT_VALID_ERROR"),
    (5, "CONSTANT_TYPE_NOT_VALID_ERROR"),
    ([int], "CONSTANT_TYPE_NOT_VALID_ERROR"),
    (list[int], "CONSTANT_TYPE_NOT_VALID_ERROR"),
    (typing.Optional[int], "CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR"),
    (typing.Any, "CONSTANT_TYPE_NOT_VALID_ERROR"),
    (int | typing.Any, "CONSTANT_TYPE_NOT_VALID_ERROR"),
    ((int, typing.Any), "CONSTANT_TYPE_NOT_VALID_ERROR"),
    (NOT_RUNTIME_PROTOCOL, "CONSTANT_TYPE_NOT_VALID_ERROR"),
    (A_TYPED_DICT, "CONSTANT_TYPE_NOT_VALID_ERROR"),
]
REFUSED_IDS = [
    "missing", "none", "none-type", "zero", "empty-text", "empty-tuple", "empty-list", "union-none-last",
    "union-none-first", "tuple-none", "tuple-none-type", "tuple-nested", "tuple-text", "tuple-generic",
    "text", "number", "list", "generic", "optional", "any", "union-with-any", "tuple-with-any", "protocol", "typed-dict",
]


def owner_with(raw_type):
    return type("Price", (), {} if raw_type is UNSET else {"_type": raw_type})


@pytest.mark.parametrize(("raw_type", "final_type", "final_name"), ACCEPTED, ids=ACCEPTED_IDS)
def test_a_valid_definition_gives_the_type_and_its_name(raw_type, final_type, final_name) -> None:
    assert process_type(owner_with(raw_type)) == (final_type, final_name)


@pytest.mark.parametrize(("raw_type", "error_name"), REFUSED, ids=REFUSED_IDS)
def test_an_invalid_definition_is_refused_with_the_error_of_the_rule_it_breaks(raw_type, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_type(owner_with(raw_type))

    assert caught.value.error_name == error_name
    assert caught.value.label == "_type"


def test_the_type_of_a_parent_class_is_inherited() -> None:
    parent = type("Parent", (), {"_type": int})
    child = type("Child", (parent,), {})

    assert process_type(child) == (int, "int")


def test_a_type_that_refuses_isinstance_is_refused_with_the_advice_for_it() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_type(owner_with(typing.Any))

    assert "use 'object'" in str(caught.value.how_to_fix)
    assert caught.value.value is typing.Any
    assert isinstance(caught.value, TypeError)


def test_a_union_with_a_generic_member_is_refused() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_type(owner_with(int | list[int]))

    assert caught.value.error_name == "CONSTANT_TYPE_NOT_VALID_ERROR"


@pytest.mark.skipif(sys.version_info >= (3, 14), reason="Python 3.14 makes typing.Union[...] the union itself, nothing is joined")
def test_a_typing_union_whose_members_cannot_be_joined_is_refused() -> None:
    class Refuses(type):
        def __or__(cls, other):
            raise TypeError("no union")

        def __ror__(cls, other):
            raise TypeError("no union")

    class Member(metaclass=Refuses):
        pass

    with pytest.raises(SimpleDefinitionError) as caught:
        process_type(owner_with(typing.Union[Member, int]))

    assert caught.value.error_name == "CONSTANT_TYPE_NOT_VALID_ERROR"
