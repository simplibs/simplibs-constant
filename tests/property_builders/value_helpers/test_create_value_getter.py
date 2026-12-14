from types import SimpleNamespace

from simplibs.constant.property_builders.value_helpers import create_value_getter

META = SimpleNamespace(value_type=int)


def test_the_getter_of_an_element_returns_its_own_value() -> None:
    getter = create_value_getter(META, None)

    assert getter(SimpleNamespace(_value=5)) == 5


def test_the_getter_of_an_inner_element_returns_the_value_of_that_element() -> None:
    getter = create_value_getter(META, ("price",))
    owner = SimpleNamespace(price=SimpleNamespace(value=7))

    assert getter(owner) == 7


def test_the_getter_follows_a_path_of_several_names() -> None:
    getter = create_value_getter(META, ("left", "right"))
    owner = SimpleNamespace(left=SimpleNamespace(right=SimpleNamespace(value=9)))

    assert getter(owner) == 9


def test_the_getter_is_annotated_with_the_type_of_the_value() -> None:
    assert create_value_getter(META, None).__annotations__ == {"return": int}
    assert create_value_getter(META, ("price",)).__annotations__ == {"return": int}
