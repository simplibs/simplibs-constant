from typing import Any

import pytest
from simplibs.constant._tools import format_type_name


class E1:
    pass


@pytest.mark.parametrize(
    ("value_type", "text"),
    [
        (int, "int"),
        (E1, "E1"),
        (int | E1, "int | E1"),
        ((int, E1), "int | E1"),
        (bool | None, "bool | None"),
        (type(None), "None"),
        (Any, "Any"),
        ("int", "int"),
    ],
    ids=["class", "own-class", "union", "tuple", "union-with-none", "none-type", "any", "string"],
)
def test_one_type_has_one_text_without_the_module(value_type, text) -> None:
    assert format_type_name(value_type) == text
