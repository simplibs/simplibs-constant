import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from types import SimpleNamespace

from simplibs.constant.property_builders import create_value_property

META = SimpleNamespace(value_type=int, value_type_name="int")


def test_a_mutable_property_has_a_getter_and_a_setter() -> None:
    prop = create_value_property(META)

    assert isinstance(prop, property)
    assert prop.fget is not None
    assert prop.fset is not None


def test_an_immutable_property_has_a_setter_that_raises_the_card_of_the_library() -> None:
    prop = create_value_property(META, mutable=False)

    assert prop.fget is not None
    with pytest.raises(SimpleRuntimeError) as caught:
        prop.fset(type("PriceInstance", (), {"_is_mutable": False})(), 5)
    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"


def test_the_property_reads_and_writes_the_value_of_an_element() -> None:
    class Holder:
        def __init__(self) -> None:
            self._value = 1
            self._locked = False

        def _root_value_setter(self, value, recalculate_up) -> None:
            self._value = value

        value = create_value_property(META)

    holder = Holder()
    holder.value = 4

    assert holder.value == 4


def test_the_property_with_a_path_reads_the_inner_element() -> None:
    prop = create_value_property(META, path=("price",))

    assert prop.fget(SimpleNamespace(price=SimpleNamespace(value=3))) == 3


def test_the_docstring_names_the_type_and_the_element_that_is_read() -> None:
    assert create_value_property(META, mutable=False).__doc__ == (
        "Value of type `int`.\n\nGetter returns the value of this element.\n"
        "The instance is immutable: assigning raises CONSTANT_VALUE_LOCKED_ERROR."
    )
    assert create_value_property(META, mutable=False, path=("price",)).__doc__ == (
        "Value of type `int`.\n\nGetter returns the value of the inner element.\n"
        "The instance is immutable: assigning raises CONSTANT_VALUE_LOCKED_ERROR."
    )


def test_the_docstring_of_a_mutable_property_describes_the_setter_too() -> None:
    assert create_value_property(META).__doc__ == (
        "Value of type `int`.\n\nGetter returns the value of this element.\n"
        "The setter normalizes the value, stores it, and triggers an update cascade upwards."
    )
