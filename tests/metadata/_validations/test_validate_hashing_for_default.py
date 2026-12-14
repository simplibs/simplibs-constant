from types import SimpleNamespace

import pytest
from simplibs.base.exceptions import SimpleInitializationError
from simplibs.constant.metadata._validations import validate_hashing_for_default
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("default", [[1], {"a": 1}, {1, 2}, [[]]], ids=["list", "dict", "set", "nested-list"])
def test_validate_hashing_for_default_contract(subtests, default) -> None:
    meta = SimpleNamespace(class_name="Price", default=default)
    valid_meta = SimpleNamespace(class_name="Price", default=5)

    exc = assert_exception_function(
        subtests,
        validate_hashing_for_default,
        invalid_params=(meta,),
        valid_params=(valid_meta,),
        exception_type=SimpleInitializationError,
        error_name="CONSTANT_META_UNHASHABLE_DEFAULT_ERROR",
        label="_default",
        expected="A hashable default value.",
        value=default,
        problem=f"An instance of '{meta.class_name}' cannot start with a non-hashable default value.",
        context=f"First instance of the constant class '{meta.class_name}'.",
        how_to_fix=(
            "Ensure that the default value is hashable.",
            "A value that cannot be hashed is a mutable one: every instance would receive the same object, "
            "so a change made through one instance would show in all the others and in the class.",
            "Examples of hashable values: int, float, str, tuple, frozenset.",
            "Examples of non-hashable values: list, dict, set, custom mutable objects.",
            "The class itself may declare such a type and default; only its instances need a hashable one.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
    assert isinstance(exc.__cause__, TypeError)


@pytest.mark.parametrize("default", [5, "text", (1, 2), frozenset({1}), None, b"x"], ids=["int", "text", "tuple", "frozenset", "none", "bytes"])
def test_a_hashable_default_is_accepted(default) -> None:
    assert validate_hashing_for_default(SimpleNamespace(class_name="Price", default=default)) is None


def test_a_tuple_that_holds_an_unhashable_item_is_refused() -> None:
    with pytest.raises(SimpleInitializationError):
        validate_hashing_for_default(SimpleNamespace(class_name="Price", default=(1, [2])))
