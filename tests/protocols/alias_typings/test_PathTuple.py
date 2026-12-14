from simplibs.constant.protocols.alias_typings import PathTuple


def test_the_alias_stands_for_a_tuple_of_attribute_names() -> None:
    assert PathTuple == tuple[str, ...]
