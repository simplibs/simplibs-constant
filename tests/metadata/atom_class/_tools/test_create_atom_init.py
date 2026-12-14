from types import SimpleNamespace

from simplibs.constant.metadata.atom_class._tools import create_atom_init
from simplibs.sentinels import UNSET


def make_instance(default):
    calls = []
    init = create_atom_init(SimpleNamespace(default=default), "PriceAtomMutableBase")
    instance = SimpleNamespace(init_mixins=lambda: calls.append("init_mixins"))
    init(instance)
    return instance, calls


def test_the_init_starts_the_instance_with_the_default_without_an_owner_and_unlocked() -> None:
    instance, _ = make_instance(5)

    assert instance._value == 5
    assert instance._owner is UNSET
    assert instance._locked is False


def test_the_init_runs_the_mixin_hooks_at_the_end() -> None:
    _, calls = make_instance(5)

    assert calls == ["init_mixins"]


def test_the_init_has_the_name_the_qualified_name_and_the_annotation_of_a_method() -> None:
    init = create_atom_init(SimpleNamespace(default=5), "PriceAtomMutableBase")

    assert init.__name__ == "__init__"
    assert init.__qualname__ == "PriceAtomMutableBase.__init__"
    assert init.__annotations__ == {"return": None}


def test_the_default_object_itself_is_used_not_a_copy() -> None:
    default = [1, 2]

    instance, _ = make_instance(default)

    assert instance._value is default
