import pytest
from typing import Any, TYPE_CHECKING
from simplibs.exception.testing import maybe_subtest
from simplibs.sentinels import UNSET, UnsetType
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike
    from simplibs.base.protocols import SimpleMixinLike


# noinspection PyTypeChecker
def assert_user_instance_creation(
    subtests: Any,
    test_class: "SimpleClassLike",
    *,
    mixins: tuple["SimpleMixinLike", ...] | UnsetType = UNSET,
    verbose: bool = True,
    intro: str = "",
) -> Any:
    """Assert that a user-configured instance of the target class can be instantiated cleanly.

    Validates that the target blueprint class instantiates successfully using optional,
    user-provided mixins or a standard vanilla configuration (without mixins). Unlike
    ``assert_instance_creation``, this function focuses purely on user-payload instantiation
    and does not run deep structural mixin attribute propagation checks.

    Args:
        subtests: The native pytest subtests fixture manager instance.
        test_class: Target class blueprint under test.
        mixins: Optional tuple of user-defined mixin classes to attach during instantiation.
            If UNSET, instantiates the target without mixins.
        verbose: Enables isolated pytest subtests reporting.
        intro: Optional prefix string added to the generated subtest identity name.

    Returns:
        The created user runtime instance, or None when the mixins check or the creation failed
        (in verbose mode the failure is recorded by its subtest and the run continues).
    """
    subintro = "test_user_instance_creation::"

    # 1. Prepare mixins tuple payload
    mixins_tuple = None
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}prepare_mixins",
        verbose=verbose,
    ):
        if mixins is UNSET:
            mixins_tuple = ()
        else:
            if not isinstance(mixins, tuple):
                pytest.fail("Parameter 'mixins' must be a tuple of mixin classes.")
            mixins_tuple = mixins

    # 1.1 Guard clause: If mixins validation failed, abort downstream instantiation
    if mixins_tuple is None:
        return None

    # 2. Instantiate target class with user mixins (or vanilla default)
    instance = None
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}create_instance",
        verbose=verbose,
    ):
        try:
            instance = test_class(mixins=mixins_tuple)
        except Exception as exc:
            pytest.fail(
                f"Unexpected error during user instance creation "
                f"with mixins={mixins_tuple}: {exc}"
            )

        assert instance is not None, (
            f"Instantiating '{getattr(test_class, '__name__', test_class)}' returned None."
        )

    return instance


_DESIGN_NOTES = """
# assert_user_instance_creation — User Instance Instantiation Gate

## Purpose
Provides a lightweight instantiation check for user-defined configuration scenarios.
It verifies that a blueprint class can be instantiated with custom user mixins or in a
vanilla (mixin-free) state without raising runtime instantiation errors.

## Execution Matrix & Sentinel Handling
1. **Mixin Normalization & Guard Gate:** Evaluates the `mixins` parameter. If left as `UNSET`, it defaults
   to an empty tuple `()`. If passed explicitly, it validates that `mixins` is formatted as a `tuple`,
   failing fast via `pytest.fail` and aborting execution via a guard clause if an invalid type is supplied.
2. **Instantiation Intercept:** Invokes `test_class(mixins=mixins_tuple)` within a protected context,
   capturing unexpected runtime exceptions and emitting clear diagnostic logs.

## Architectural Distinction
- **`assert_instance_creation`**: Internal structural gate that forces `TestMixin` injection to test
  deep feature propagation (slots, properties, methods, class attributes).
- **`assert_user_instance_creation`**: User-facing scenario gate focusing strictly on successful
  instantiation under clean or custom runtime conditions. Returns the created instance for downstream checks.
## Failed Creation
With `verbose=True` a failed creation is recorded by its subtest and the function returns `None`
(`instance` is initialised to `None` first, so the return never hits an unbound name). A caller must
not continue with `None`; `assert_simple_object` stops there.
"""
