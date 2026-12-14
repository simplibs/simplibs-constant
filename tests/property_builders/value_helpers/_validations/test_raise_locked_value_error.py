from types import SimpleNamespace
import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant.property_builders.value_helpers._validations import raise_locked_value_error
from simplibs.exception.testing import assert_exception_function


def make_instance(class_name: str, owner=None):
    cls = type(class_name, (), {})
    inst = cls()
    if owner is not None:
        inst._owner = owner
    return inst


@pytest.mark.parametrize(
    ("value", "make_target", "expected_class_name"),
    [
        (5, lambda: make_instance("AgeInstance"), "AgeInstance"),
        ("text", lambda: make_instance("NameInstance"), "NameInstance"),
        (None, lambda: make_instance("XInstance"), "XInstance"),
        (
            5,
            lambda: make_instance(
                "PriceAtomMutableBase",
                owner=make_instance("CompositePrice"),
            ),
            "CompositePrice",
        ),
    ],
    ids=["number", "text", "none", "root_from_owner_chain"],
)
def test_raise_locked_value_error_contract(subtests, value, make_target, expected_class_name) -> None:
    target = make_target()

    exc = assert_exception_function(
        subtests,
        raise_locked_value_error,
        invalid_params=(value, target),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALUE_LOCKED_ERROR",
        label="_locked",
        expected="An unlocked instance.",
        value=value,
        problem=f"Instance '{expected_class_name}' is locked and its value cannot be modified.",
        context=f"{expected_class_name}.value = {value!r}",
        how_to_fix=(
            "Unlock the instance before modifying its value.",
            "If a mixin locked the instance, use the unlock of that mixin, for example:",
            "    obj.unlock()",
        ),
        exception=AttributeError,
        verbose=False,
    )

    assert isinstance(exc, AttributeError)


def test_the_card_of_an_immutable_instance_says_so_and_offers_no_unlock() -> None:
    target = make_instance("PriceInstance")
    target._is_mutable = False

    with pytest.raises(SimpleRuntimeError) as caught:
        raise_locked_value_error(5, target)

    assert caught.value.error_name == "CONSTANT_VALUE_LOCKED_ERROR"
    assert caught.value.problem == "Instance 'PriceInstance' is immutable and its value cannot be modified."
    assert caught.value.expected == "A mutable instance."
    assert "unlock" not in str(caught.value.how_to_fix)
    assert isinstance(caught.value, AttributeError)


def test_the_root_walk_ends_on_the_sentinel_of_the_library_and_names_the_real_class() -> None:
    target = make_instance("PriceInstance")
    target._owner = __import__("simplibs.sentinels", fromlist=["UNSET"]).UNSET

    with pytest.raises(SimpleRuntimeError) as caught:
        raise_locked_value_error(5, target)

    assert "PriceInstance" in caught.value.problem
    assert "UnsetType" not in str(caught.value)
