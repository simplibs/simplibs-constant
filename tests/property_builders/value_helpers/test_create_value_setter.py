import sys
from types import SimpleNamespace

import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant.property_builders.value_helpers import create_value_setter

# The package exports the function under the name of its module, so the module is taken from `sys.modules`
SETTER_MODULE = sys.modules["simplibs.constant.property_builders.value_helpers.create_value_setter"]


class Price:
    pass


META = SimpleNamespace(value_type=int, owner_class=Price)


@pytest.fixture
def writes(monkeypatch) -> list:
    """The calls of `write_value` that the setter makes; nothing is really written."""
    calls = []
    monkeypatch.setattr(SETTER_MODULE, "write_value", lambda instance, value: calls.append((instance, value)))
    return calls


def test_the_setter_hands_the_instance_and_the_value_to_the_write(writes) -> None:
    element = SimpleNamespace(_locked=False)

    create_value_setter(META)(element, 5)

    assert writes == [(element, 5)]


def test_the_setter_of_an_inner_element_writes_the_inner_element(writes) -> None:
    owner = SimpleNamespace(_locked=False, price=SimpleNamespace(_locked=False))

    create_value_setter(META, ("price",))(owner, 8)

    assert writes == [(owner.price, 8)]


def test_a_locked_instance_refuses_the_value_and_nothing_is_written(writes) -> None:
    element = SimpleNamespace(_locked=True)

    with pytest.raises(SimpleRuntimeError) as caught:
        create_value_setter(META)(element, 5)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert caught.value.value == 5
    assert writes == []


def test_the_lock_of_the_owner_is_checked_not_the_lock_of_the_inner_element(writes) -> None:
    owner = SimpleNamespace(_locked=True, price=SimpleNamespace(_locked=False))

    with pytest.raises(SimpleRuntimeError):
        create_value_setter(META, ("price",))(owner, 5)

    assert writes == []


def test_locked_error_reports_the_class_of_the_locked_owner(writes) -> None:
    root = type("OrderComposite", (), {})()
    root._locked = True
    root.price = type("MoneyAtom", (), {})()

    with pytest.raises(SimpleRuntimeError) as caught:
        create_value_setter(META, ("price",))(root, 5)

    assert "OrderComposite" in str(caught.value)


def test_a_failure_of_the_write_goes_through_the_setter(monkeypatch) -> None:
    def failing(instance, value):
        raise ValueError("refused")

    monkeypatch.setattr(SETTER_MODULE, "write_value", failing)

    with pytest.raises(ValueError, match="refused"):
        create_value_setter(META)(SimpleNamespace(_locked=False), 5)


def test_the_setter_is_annotated_with_the_type_of_the_value() -> None:
    assert create_value_setter(META).__annotations__ == {"value": int, "return": None}
