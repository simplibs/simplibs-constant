from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET, UnsetType
# Inners
from .asserts.base import (
    assert_class_inheritance,
    assert_instance_creation,
    assert_user_instance_creation,
    assert_value_change,
)
from .asserts.methods import assert_validate_method
from .asserts.mutability import assert_mutable_behavior, assert_immutable_behavior
# Annotations
if TYPE_CHECKING:
    from simplibs.base.protocols import SimpleMixinLike
    from ..protocols import SimpleClassLike


def assert_simple_constant(
    subtests: Any,
    test_class: "SimpleClassLike",
    *,
    mixins: tuple["SimpleMixinLike", ...] | UnsetType = UNSET,
    test_value_change: Any | UnsetType = UNSET,
    test_mutability: Any | UnsetType = UNSET,
    test_immutability: Any | UnsetType = UNSET,
    verbose: bool = True,
    intro: str = "",
    deep_check: bool = True,
) -> Any:
    """Run the standard test suite for a SimpleConstant subclass.

    Stages:
      1. shallow: inheritance and instantiation (with the user mixins, if any),
      2. parameter tests: value change, mutable and immutable behavior contracts,
      3. deep: synthetic TestMixin injection and `_validate` unit test (if overridden).

    Returns the instance created in the shallow stage (or None when creation failed).
    """
    # 1. SHALLOW TESTS
    assert_class_inheritance(
        subtests,
        test_class,
        verbose=verbose,
        intro=intro,
    )
    instance = assert_user_instance_creation(
        subtests,
        test_class,
        mixins=mixins,
        verbose=verbose,
        intro=intro,
    )
    if instance is None:
        return None

    # 2. PARAMETER TESTS
    if test_value_change is not UNSET:
        assert_value_change(
            subtests,
            instance,
            value=test_value_change,
            verbose=verbose,
            intro=intro,
        )

    verbose_value_change = test_value_change is UNSET
    if test_mutability is not UNSET:
        assert_mutable_behavior(
            subtests,
            test_class,
            new_value=test_mutability,
            verbose=verbose,
            verbose_value_change=verbose_value_change,
            intro=intro,
        )
    if test_immutability is not UNSET:
        assert_immutable_behavior(
            subtests,
            test_class,
            new_value=test_immutability,
            verbose=verbose,
            intro=intro,
        )

    # 3. DEEP TESTS
    if deep_check:
        assert_instance_creation(
            subtests,
            test_class,
            verbose=verbose,
            intro=intro,
        )
        if "_validate" in test_class.__dict__:
            assert_validate_method(
                subtests,
                test_class,
                verbose=verbose,
                intro=intro,
            )

    return instance


_DESIGN_NOTES = """
# assert_simple_constant — The Standard Suite for a Constant Class

## Purpose
The one call a user makes to test a constant class. It runs the single asserts in three stages and
returns the instance created in the first one.

## Stages
1. **Shallow:** inheritance, then creation with the user's mixins. If creation fails, the run stops
and returns `None`.
2. **Parameters:** a value change, the mutable and the immutable contract, each only when a test
   value
was given.
3. **Deep:** creation with `TestMixin`, and `assert_validate_method` when the class defines
   `_validate`.

"""
