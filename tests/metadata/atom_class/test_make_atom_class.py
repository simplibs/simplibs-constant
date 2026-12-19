import weakref
from types import SimpleNamespace

import pytest
from simplibs.base import InstanceBase, SimpleMixin
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant, settings
from simplibs.constant._constants import ATOM_RESERVED_NAMES
from simplibs.constant.metadata.atom_class import make_atom_class
from simplibs.sentinels import UNSET


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0


def new_atom(*, mutable=True):
    """An atom as `create_instance` builds it: the atom class is only a base, so it is called through `__new__` and `__init__`."""
    atom_class = make_atom_class(Age.meta, mutable=mutable)
    atom = atom_class.__new__(atom_class)
    atom.__init__()
    return atom


def test_the_mutable_atom_class_is_named_after_the_class() -> None:
    assert make_atom_class(Age.meta).__name__ == "AgeAtomMutableBase"
    assert make_atom_class(Age.meta, mutable=False).__name__ == "AgeAtomImmutableBase"


def test_the_atom_class_derives_from_the_instance_base_and_the_declared_class() -> None:
    atom = make_atom_class(Age.meta)

    assert atom.__bases__ == (InstanceBase, Age)


def test_the_atom_class_carries_its_markers() -> None:
    atom = make_atom_class(Age.meta)

    assert atom.__dict__["__instantiable__"] is True
    assert atom.__metadata__ is Age.meta
    assert atom.__reserved_names__ is ATOM_RESERVED_NAMES
    assert atom._is_mutable is True
    assert make_atom_class(Age.meta, mutable=False)._is_mutable is False


def test_the_atom_class_holds_the_value_the_owner_and_the_lock_in_slots() -> None:
    assert make_atom_class(Age.meta).__slots__ == ("_value", "_owner", "_locked")


def test_only_the_mutable_atom_class_can_change_its_value_from_inside() -> None:
    assert "_plan_down" in make_atom_class(Age.meta).__dict__
    assert "_plan_down" not in make_atom_class(Age.meta, mutable=False).__dict__


def test_the_value_property_of_the_immutable_atom_class_has_a_setter_that_only_refuses() -> None:
    assert make_atom_class(Age.meta).__dict__["value"].fset is not None
    assert make_atom_class(Age.meta, mutable=False).__dict__["value"].fset is not None


def test_the_value_of_an_immutable_atom_cannot_be_assigned_and_the_card_says_it_is_immutable() -> None:
    atom = new_atom(mutable=False)

    with pytest.raises(SimpleRuntimeError) as caught:
        atom.value = 9

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert "immutable" in caught.value.problem
    assert atom.value == 5


def test_a_new_atom_starts_with_the_default_without_an_owner_and_unlocked() -> None:
    atom = new_atom()

    assert atom.value == 5
    assert atom.owner is UNSET
    assert atom._locked is False


def test_the_owner_property_returns_the_owner() -> None:
    atom = new_atom()
    owner = object()
    atom._owner = owner

    assert atom.owner is owner


def test_a_mutable_atom_changes_its_value() -> None:
    atom = new_atom()

    atom.value = 9

    assert atom.value == 9


def test_a_value_that_is_refused_leaves_the_atom_unchanged() -> None:
    atom = new_atom()

    with pytest.raises(SimpleRuntimeError) as caught:
        atom.value = -1

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
    assert atom.value == 5


def test_setting_none_gives_the_default_again() -> None:
    atom = new_atom()
    atom.value = 9

    atom.value = None

    assert atom.value == 5


def test_an_immutable_atom_has_no_setter() -> None:
    atom = new_atom(mutable=False)

    with pytest.raises(AttributeError):
        atom.value = 9

    assert atom.value == 5


def test_a_locked_atom_refuses_a_new_value() -> None:
    atom = new_atom()
    atom._locked = True

    with pytest.raises(SimpleRuntimeError) as caught:
        atom.value = 9

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert atom.value == 5


def test_the_owner_is_asked_for_its_value_once_when_the_value_changes_and_not_when_it_stays() -> None:
    calls = []

    def compose(planned):
        calls.append("compose")
        return 8, True

    atom = new_atom()
    atom._owner = SimpleNamespace(_owner=UNSET, _value=8, _locked=False, _compose=compose)

    atom.value = 8
    atom.value = 8

    assert calls == ["compose"]


def test_a_change_of_the_value_is_reported_to_the_log(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append((cls, value, event)))
    atom = new_atom()

    atom.value = 12

    assert received == [(Age, 12, "set")]


def test_the_atom_can_be_weakly_referenced() -> None:
    atom = new_atom()

    assert weakref.ref(atom)() is atom


def test_the_atom_class_of_a_constant_with_a_mixin_runs_the_hook_of_the_mixin() -> None:
    log = []

    class Counter(SimpleMixin):
        __slots__ = ()
        _state_slots = ("_cnt",)

        def init_mixins(self) -> None:
            log.append("init")
            self._cnt = self._value

        def double(self) -> int:
            return self._cnt * 2

    instance = Age(mixins=(Counter,))

    assert log == ["init"]
    assert instance.double() == 10


@pytest.mark.parametrize("mutable", [True, False], ids=["mutable", "immutable"])
def test_the_atom_class_belongs_to_the_module_of_the_declared_class(mutable) -> None:
    assert make_atom_class(Age.meta, mutable=mutable).__module__ == Age.__module__
