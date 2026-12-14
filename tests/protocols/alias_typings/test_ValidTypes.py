from types import UnionType

from simplibs.constant.protocols.alias_typings import ValidTypes


def test_the_alias_stands_for_a_type_or_a_union_of_types() -> None:
    assert ValidTypes == type | UnionType
