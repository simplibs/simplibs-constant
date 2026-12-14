from types import SimpleNamespace

import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant.metadata.atom_class._tools import create_root_value_setter
from simplibs.sentinels import UNSET


def make_instance(value=1, owner=UNSET, default=9):
    normalized = []

    def normalize(new_value, process_none=False):
        normalized.append((new_value, process_none))
        if new_value is None:
            return default
        if new_value == "bad":
            raise SimpleRuntimeError(error_name="REFUSED", exception=ValueError)
        return new_value

    return SimpleNamespace(_value=value, _owner=owner, normalize=normalize), normalized


class Price:
    pass


SETTER = create_root_value_setter(SimpleNamespace(owner_class=Price), "PriceAtomMutableBase")


def test_a_new_value_is_normalized_and_stored() -> None:
    instance, normalized = make_instance()

    SETTER(instance, 5)

    assert instance._value == 5
    assert normalized == [(5, True)]


def test_none_is_replaced_by_the_default_through_the_normalization() -> None:
    instance, _ = make_instance(value=1, default=9)

    SETTER(instance, None)

    assert instance._value == 9


def test_a_value_that_is_refused_changes_nothing() -> None:
    instance, _ = make_instance(value=1)

    with pytest.raises(SimpleRuntimeError):
        SETTER(instance, "bad")

    assert instance._value == 1


def test_the_owner_is_told_to_recalculate_when_the_value_changes() -> None:
    calls = []
    owner = SimpleNamespace(_recalculate_self=lambda: calls.append("recalculate"))
    instance, _ = make_instance(owner=owner)

    SETTER(instance, 5)

    assert calls == ["recalculate"]


def test_the_owner_is_not_told_when_the_value_stays_the_same() -> None:
    calls = []
    owner = SimpleNamespace(_recalculate_self=lambda: calls.append("recalculate"))
    instance, _ = make_instance(value=5, owner=owner)

    SETTER(instance, 5)

    assert calls == []


def test_the_owner_is_not_told_when_the_cascade_is_switched_off() -> None:
    calls = []
    owner = SimpleNamespace(_recalculate_self=lambda: calls.append("recalculate"))
    instance, _ = make_instance(owner=owner)

    SETTER(instance, 5, recalculate_up=False)

    assert instance._value == 5
    assert calls == []


def test_an_instance_without_an_owner_changes_without_a_cascade() -> None:
    instance, _ = make_instance(owner=UNSET)

    SETTER(instance, 5)

    assert instance._value == 5


def test_the_setter_has_the_name_the_qualified_name_and_the_annotations_of_a_method() -> None:
    assert SETTER.__name__ == "_root_value_setter"
    assert SETTER.__qualname__ == "PriceAtomMutableBase._root_value_setter"
    assert SETTER.__annotations__ == {"value": __import__("typing").Any, "recalculate_up": bool, "return": bool}


def test_the_setter_tells_whether_the_value_changed() -> None:
    instance, _ = make_instance(value=1)

    assert SETTER(instance, 5) is True
    assert SETTER(instance, 5) is False


def test_the_same_value_of_another_type_is_a_change() -> None:
    instance, _ = make_instance(value=1)

    assert SETTER(instance, True) is True
    assert instance._value is True


def test_an_unhashable_value_is_refused_and_nothing_is_changed() -> None:
    instance, _ = make_instance(value=1)

    with pytest.raises(SimpleRuntimeError) as caught:
        SETTER(instance, [1])

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_HASHABLE_ERROR"
    assert "Price" in caught.value.context
    assert isinstance(caught.value.__cause__, TypeError)
    assert instance._value == 1


def test_the_hash_is_taken_of_the_normalized_value() -> None:
    instance, _ = make_instance(value=1, default=9)

    SETTER(instance, None)

    assert instance._value == 9


def test_a_value_that_cannot_be_compared_is_stored() -> None:
    class Hostile(int):
        def __eq__(self, other):
            raise RuntimeError("no ==")

        __hash__ = int.__hash__

    old = Hostile(1)
    new = Hostile(1)
    instance = SimpleNamespace(_value=old, _owner=UNSET, normalize=lambda value, process_none=False: value)

    assert SETTER(instance, new) is True
    assert instance._value is new
