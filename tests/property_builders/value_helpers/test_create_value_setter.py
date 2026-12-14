from types import SimpleNamespace

import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import settings
from simplibs.constant.property_builders.value_helpers import create_value_setter



class Price:
    pass


META = SimpleNamespace(value_type=int, owner_class=Price)


def make_element(locked=False, changed=True, stored=7):
    calls = []

    def root_value_setter(value, recalculate_up):
        calls.append((value, recalculate_up))
        return changed

    element = SimpleNamespace(_locked=locked, _value=stored, _root_value_setter=root_value_setter)
    return element, calls


def test_the_setter_hands_the_value_to_the_root_setter_with_the_cascade_on() -> None:
    element, calls = make_element()

    create_value_setter(META)(element, 5)

    assert calls == [(5, True)]


def test_the_setter_of_an_inner_element_changes_the_inner_element() -> None:
    owner = SimpleNamespace(_locked=False)
    owner.price, calls = make_element()

    create_value_setter(META, ("price",))(owner, 8)

    assert calls == [(8, True)]


def test_a_locked_instance_refuses_the_value_and_nothing_is_changed() -> None:
    element, calls = make_element(locked=True)

    with pytest.raises(SimpleRuntimeError) as caught:
        create_value_setter(META)(element, 5)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert caught.value.value == 5
    assert calls == []


def test_the_lock_of_the_owner_is_checked_not_the_lock_of_the_inner_element() -> None:
    owner = SimpleNamespace(_locked=True)
    owner.price, calls = make_element()

    with pytest.raises(SimpleRuntimeError):
        create_value_setter(META, ("price",))(owner, 5)

    assert calls == []


def test_locked_error_reports_root_owner_class_name() -> None:
    root_cls = type("OrderComposite", (), {})
    inner_cls = type("MoneyAtom", (), {})

    root = root_cls()
    root._locked = True
    inner = inner_cls()
    inner._owner = root
    inner._root_value_setter = lambda value, recalculate_up: True
    root.price = inner

    with pytest.raises(SimpleRuntimeError) as caught:
        create_value_setter(META, ("price",))(root, 5)

    assert "OrderComposite" in str(caught.value)


def test_the_change_of_an_element_is_reported_to_the_log(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append((cls, value, event)))
    element, _ = make_element()

    create_value_setter(META)(element, 5)

    assert received == [(Price, 7, "set")]   # the declared class and the value that was stored, not the one that was given


def test_the_change_of_an_inner_element_is_not_reported_by_the_owner(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append(event))
    owner = SimpleNamespace(_locked=False)
    owner.price, _ = make_element()

    create_value_setter(META, ("price",))(owner, 5)

    assert received == []


def test_a_failure_of_the_root_setter_is_not_logged(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append(event))

    def failing(value, recalculate_up):
        raise ValueError("refused")

    element = SimpleNamespace(_locked=False, _value=0, _root_value_setter=failing)

    with pytest.raises(ValueError):
        create_value_setter(META)(element, 5)

    assert received == []


def test_the_setter_is_annotated_with_the_type_of_the_value() -> None:
    assert create_value_setter(META).__annotations__ == {"value": int, "return": None}

def test_a_write_that_changes_nothing_is_not_logged(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append(event))
    element, calls = make_element(changed=False)

    create_value_setter(META)(element, 5)

    assert calls == [(5, True)]
    assert received == []


def test_a_hook_that_raises_leaves_the_setter_after_the_value_was_stored(monkeypatch) -> None:
    def failing_hook(cls, value, event):
        raise RuntimeError("hook")

    monkeypatch.setattr(settings, "on_value_change", failing_hook)
    element, calls = make_element()

    with pytest.raises(RuntimeError):
        create_value_setter(META)(element, 5)

    assert calls == [(5, True)]
