import pytest
from simplibs.base import InstanceBase, InstanceProfile, SimpleBaseMetadata
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.constant import SimpleConstant, SimpleConstantMetadata
from simplibs.sentinels import UNSET


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0


class Numbers(SimpleConstant):
    _type = list
    _default = []


def test_the_metadata_adds_its_own_fields_to_those_of_the_base() -> None:
    assert issubclass(SimpleConstantMetadata, SimpleBaseMetadata)
    assert SimpleConstantMetadata.__slots__ == (
        "value_type", "default", "validate", "value_type_name", "is_constant",
        "_atom_class_mutable", "_atom_class_immutable",
    )


def test_the_metadata_of_a_class_holds_the_type_the_default_and_the_rule() -> None:
    meta = Age.meta

    assert meta.is_constant is True
    assert meta.value_type is int
    assert meta.value_type_name == "int"
    assert meta.default == 5
    assert meta.validate(5) is True
    assert meta.validate(-1) is False


def test_the_atom_classes_are_not_built_when_the_class_is_declared() -> None:
    class Fresh(SimpleConstant):
        _type = int
        _default = 1

    assert Fresh.meta._atom_class_mutable is UNSET
    assert Fresh.meta._atom_class_immutable is UNSET


def test_the_atom_class_is_built_on_the_first_use_and_then_reused() -> None:
    meta = Age.meta

    assert meta.atom_class_mutable is meta.atom_class_mutable
    assert meta.atom_class_immutable is meta.atom_class_immutable
    assert meta.atom_class_mutable is not meta.atom_class_immutable
    assert issubclass(meta.atom_class_mutable, InstanceBase)


@pytest.mark.parametrize(("mutable", "as_atom"), [(True, True), (True, False), (False, True), (False, False)])
def test_the_profile_of_a_constant_is_always_atomic_with_unique_names(mutable, as_atom) -> None:
    profile = Age.meta.build_profile(as_atom, mutable)

    assert profile == InstanceProfile(is_atom=True, mutable=mutable, default=5, names_unique=True)


@pytest.mark.parametrize("atom_class_name", ["atom_class_mutable", "atom_class_immutable"])
def test_an_atom_class_needs_a_hashable_default(atom_class_name) -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        getattr(Numbers.meta, atom_class_name)

    assert caught.value.error_name == "CONSTANT_META_UNHASHABLE_DEFAULT_ERROR"


def test_the_profile_does_not_check_the_default_any_more() -> None:
    assert Numbers.meta.build_profile(True, False).default == []
    assert Numbers.meta.build_profile(True, True).default == []


def test_two_threads_arriving_together_get_one_and_the_same_atom_class() -> None:
    import threading

    class Counter(SimpleConstant):
        _type = int
        _default = 0

    results = []
    barrier = threading.Barrier(8)

    def worker():
        barrier.wait()
        results.append(Counter.meta.atom_class_mutable)

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(results) == 8
    assert all(result is results[0] for result in results)


def test_the_instance_base_class_follows_the_mutability_of_the_profile() -> None:
    meta = Age.meta

    assert meta.instance_base_class(meta.build_profile(True, True)) is meta.atom_class_mutable
    assert meta.instance_base_class(meta.build_profile(True, False)) is meta.atom_class_immutable


@pytest.mark.parametrize("variant", ["mutable", "immutable"])
def test_an_atom_class_made_by_another_thread_while_waiting_for_the_lock_is_reused(monkeypatch, variant) -> None:
    import sys

    # `simplibs.constant.SimpleConstantMetadata` is the class in the package namespace, so the module comes from here
    module = sys.modules[SimpleConstantMetadata.__module__]

    class Counter(SimpleConstant):
        _type = int
        _default = 0

    made_meanwhile = object()
    field = f"_atom_class_{variant}"

    class LockThatLetsAnotherThreadFinish:
        def __enter__(self):
            setattr(Counter.meta, field, made_meanwhile)

        def __exit__(self, *exc):
            return False

    monkeypatch.setattr(module, "_ATOM_CLASS_LOCK", LockThatLetsAnotherThreadFinish())

    assert getattr(Counter.meta, f"atom_class_{variant}") is made_meanwhile
