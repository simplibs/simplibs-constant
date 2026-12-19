import pytest
from simplibs.base import SimpleBase, SimpleMixin
from simplibs.base.exceptions import SimpleDefinitionError, SimpleInitializationError, SimpleRuntimeError
from simplibs.constant import SimpleConstant, SimpleConstantMetadata
from simplibs.sentinels import UNSET


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        if value < 0:
            return cls.bool_or_raise_validate_error(value, "must not be negative", return_bool=return_bool)
        return True


def test_the_constant_is_a_core_class_of_the_base_with_the_constant_metadata() -> None:
    assert issubclass(SimpleConstant, SimpleBase)
    assert SimpleConstant.__core_class__ is True
    assert SimpleConstant.__instantiable__ is False
    assert SimpleConstant.__metadata_process__ is SimpleConstantMetadata
    assert SimpleConstant.meta is UNSET


def test_the_constant_declares_no_type_and_no_default() -> None:
    assert SimpleConstant._type is UNSET
    assert SimpleConstant._default is UNSET


def test_the_default_rule_accepts_everything() -> None:
    assert SimpleConstant._validate(object()) is True
    assert SimpleConstant._validate(None, return_bool=True) is True


def test_the_constant_itself_cannot_be_instantiated() -> None:
    with pytest.raises(SimpleInitializationError) as caught:
        SimpleConstant()

    assert caught.value.error_name == "BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR"


def test_a_declared_class_gets_the_metadata_of_the_constant() -> None:
    assert isinstance(Age.meta, SimpleConstantMetadata)
    assert Age.meta.value_type is int
    assert Age.meta.value_type_name == "int"
    assert Age.meta.default == 5
    assert Age.meta.is_constant is True
    assert Age.meta.name_snake == "age"


def test_a_class_declared_on_a_declared_class_gets_its_own_metadata() -> None:
    class Retirement(Age):
        _default = 65

    assert Retirement.meta is not Age.meta
    assert Retirement.meta.default == 65
    assert Retirement.meta.blueprint_path == "Retirement(Age)"
    assert Age.meta.default == 5


@pytest.mark.parametrize(
    ("body", "error_name"),
    [
        ({}, "CONSTANT_TYPE_NOT_DEFINED_ERROR"),
        ({"_type": None}, "CONSTANT_TYPE_IS_NONE_ERROR"),
        ({"_type": int | None, "_default": 1}, "CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR"),
        ({"_type": int}, "CONSTANT_DEFAULT_NOT_DEFINED_ERROR"),
        ({"_type": int, "_default": None}, "CONSTANT_DEFAULT_IS_NONE_ERROR"),
        ({"_type": int, "_default": "a"}, "CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR"),
    ],
    ids=["no-type", "type-none", "type-union-none", "no-default", "default-none", "default-wrong-type"],
)
def test_a_class_with_a_wrong_definition_is_refused_when_it_is_declared(body, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        type("Broken", (SimpleConstant,), body)

    assert caught.value.error_name == error_name


def test_a_default_that_the_own_rule_rejects_is_refused_when_the_class_is_declared() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        class Broken(SimpleConstant):
            _type = int
            _default = -1

            @classmethod
            def _validate(cls, value, *, return_bool=False):
                return value >= 0

    assert caught.value.error_name == "CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR"


def test_a_class_with_an_invalid_name_is_refused_when_it_is_declared() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        type("bad_name", (SimpleConstant,), {"_type": int, "_default": 1})

    assert caught.value.error_name == "BASE_NAMES_CLASS_NAME_HAS_UNDERSCORE_ERROR"


def test_validate_type_accepts_the_type_and_refuses_another_one() -> None:
    assert Age.validate_type(1) is True
    assert Age.validate_type("x", return_bool=True) is False
    with pytest.raises(SimpleRuntimeError) as caught:
        Age.validate_type("x")
    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"


def test_validate_applies_the_type_and_the_own_rule() -> None:
    assert Age.validate(3) is True
    with pytest.raises(SimpleRuntimeError) as caught:
        Age.validate(-1)
    assert caught.value.error_name == "CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR"
    assert Age.validate(-1, return_bool=True) is False


@pytest.mark.parametrize(("value", "valid"), [(3, True), (0, True), (-1, False), ("x", False), (None, False), (1.5, False)], ids=["three", "zero", "negative", "text", "none", "float"])
def test_is_valid_never_raises_and_says_yes_or_no(value, valid) -> None:
    assert Age.is_valid(value) is valid


def test_normalize_returns_a_valid_value_and_replaces_none_only_when_asked() -> None:
    assert Age.normalize(7) == 7
    assert Age.normalize(None, process_none=True) == 5
    with pytest.raises(SimpleRuntimeError) as caught:
        Age.normalize(None)
    assert caught.value.error_name == "CONSTANT_VALUE_IS_NONE_ERROR"


def test_bool_or_raise_validate_error_gives_false_or_raises_the_custom_rejection() -> None:
    assert Age.bool_or_raise_validate_error(-1, "problem", return_bool=True) is False
    with pytest.raises(SimpleRuntimeError) as caught:
        Age.bool_or_raise_validate_error(-1, "problem")
    assert caught.value.error_name == "CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR"


def test_a_new_instance_has_the_default_and_the_name_of_the_class() -> None:
    instance = Age()

    assert instance.value == 5
    assert type(instance).__name__ == "AgeInstance"
    assert isinstance(instance, Age)
    assert str(instance) == "Age"


def test_the_instance_can_change_its_value_and_refuses_an_invalid_one() -> None:
    instance = Age()
    instance.value = 10

    with pytest.raises(SimpleRuntimeError):
        instance.value = -4

    assert instance.value == 10


def test_instances_share_one_class_and_the_immutable_ones_have_their_own() -> None:
    assert type(Age()) is type(Age())
    assert type(Age(mutable=False)) is type(Age(mutable=False))
    assert type(Age(mutable=False)) is not type(Age())


def test_an_immutable_instance_keeps_the_default_and_has_no_setter() -> None:
    instance = Age(mutable=False)

    assert instance.value == 5
    with pytest.raises(AttributeError):
        instance.value = 1


def test_the_as_atom_argument_changes_nothing_for_a_constant() -> None:
    assert type(Age(as_atom=True)) is type(Age(as_atom=False))
    assert Age(as_atom=True).value == 5


@pytest.mark.parametrize("mutable", [True, False], ids=["mutable", "immutable"])
def test_an_instance_of_a_constant_with_an_unhashable_default_is_refused(mutable) -> None:
    class Numbers(SimpleConstant):
        _type = list
        _default = []

    with pytest.raises(SimpleInitializationError) as caught:
        Numbers(mutable=mutable)
    assert caught.value.error_name == "CONSTANT_META_UNHASHABLE_DEFAULT_ERROR"


def test_the_class_of_a_constant_with_an_unhashable_default_stays_free() -> None:
    class Numbers(SimpleConstant):
        _type = list
        _default = []

    assert Numbers.is_valid([1, 2]) is True
    assert Numbers.normalize([1, 2]) == [1, 2]
    assert Numbers.validate([3], return_bool=True) is True
    assert Numbers.meta.default == []


def test_a_mixin_adds_behaviour_to_the_instance() -> None:
    class Doubling(SimpleMixin):
        __slots__ = ()

        def double(self) -> int:
            return self._value * 2

    assert Age(mixins=(Doubling,)).double() == 10
    assert Age(mixins=(Doubling,), mutable=False).double() == 10


@pytest.mark.parametrize(
    ("flags", "kwargs", "error_name"),
    [
        ({"_composite_only": True}, {}, "BASE_MIXINS_COMPOSITE_ONLY_ON_CONSTANT_ERROR"),
        ({"_mutable_only": True}, {"mutable": False}, "BASE_MIXINS_MUTABLE_ONLY_ON_IMMUTABLE_ERROR"),
        ({"_immutable_only": True}, {}, "BASE_MIXINS_IMMUTABLE_ONLY_ON_MUTABLE_ERROR"),
        ({"_allowed_types": str}, {}, "BASE_MIXINS_DEFAULT_TYPE_NOT_SUPPORTED_ERROR"),
    ],
    ids=["composite-only", "mutable-only", "immutable-only", "allowed-types"],
)
def test_a_mixin_that_does_not_fit_a_constant_is_refused(flags, kwargs, error_name) -> None:
    mixin = type("Strict", (SimpleMixin,), {"__slots__": (), **flags})

    with pytest.raises(SimpleInitializationError) as caught:
        Age(mixins=(mixin,), **kwargs)

    assert caught.value.error_name == error_name


@pytest.mark.parametrize("body", [{"owner": property(lambda self: 1)}, {"_state_slots": ("_locked",)}], ids=["attribute", "state-slot"])
def test_a_mixin_that_uses_a_name_of_the_atom_is_refused(body) -> None:
    mixin = type("Shadow", (SimpleMixin,), {"__slots__": (), **body})

    with pytest.raises(SimpleInitializationError) as caught:
        Age(mixins=(mixin,))

    assert caught.value.error_name == "BASE_MIXINS_RESERVED_NAMES_ERROR"



def test_an_immutable_instance_refuses_assignment_with_the_card_of_the_library() -> None:
    class Level(SimpleConstant):
        _type = int
        _default = 1

    level = Level(mutable=False)

    with pytest.raises(SimpleRuntimeError) as caught:
        level.value = 2

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert "immutable" in caught.value.problem
    assert level.value == 1


def test_two_instances_never_share_a_mutable_value_and_the_class_default_stays_clean() -> None:
    class Items(SimpleConstant):
        _type = tuple
        _default = ()

    first, second = Items(), Items()
    first.value = (1,)

    assert second.value == ()
    assert Items.meta.default == ()


def test_an_instance_refuses_a_value_that_cannot_be_hashed() -> None:
    class Numbers(SimpleConstant):
        _type = tuple | list
        _default = ()

    instance = Numbers()

    with pytest.raises(SimpleRuntimeError) as caught:
        instance.value = [1, 2]

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_HASHABLE_ERROR"
    assert instance.value == ()


def test_a_value_of_another_type_that_compares_equal_is_stored_as_given() -> None:
    class Level(SimpleConstant):
        _type = int
        _default = 1

    level = Level()
    level.value = True

    assert level.value is True


def test_the_hook_gets_the_declared_class_the_stored_value_and_only_a_real_change() -> None:
    from simplibs.constant import settings

    class Level(SimpleConstant):
        _type = int
        _default = 1

    calls = []
    settings.on_value_change = lambda cls, value, event: calls.append((cls, value, event))
    try:
        level = Level()
        level.value = 1
        level.value = 5
        level.value = 5
        level.value = None
    finally:
        settings.on_value_change = None

    assert calls == [(Level, 5, "set"), (Level, 1, "set")]


def test_the_name_of_the_hook_for_mixins_stays_reserved() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        class Hooked(SimpleConstant):
            _type = int
            _default = 1

            def init_mixins(self) -> None:
                pass

    assert caught.value.error_name == "BASE_META_RESERVED_ATTRIBUTE_ERROR"


def test_the_rule_runs_once_for_a_write() -> None:
    calls = []

    class Counted(SimpleConstant):
        _type = int
        _default = 1

        @classmethod
        def _validate(cls, value, *, return_bool=False):
            calls.append(value)
            return True

    instance = Counted()
    calls.clear()

    instance.value = 5

    assert calls == [5]


def test_a_copy_takes_over_the_value_and_the_lock_and_stays_independent() -> None:
    import copy

    class Age(SimpleConstant):
        _type = int
        _default = 1

    original = Age()
    original.value = 7
    original._locked = True

    duplicate = copy.copy(original)

    assert (duplicate.value, duplicate._locked) == (7, True)
    duplicate._locked = False
    duplicate.value = 9
    assert (original.value, original._locked) == (7, True)
