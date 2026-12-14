import pytest
from typing import Any
from simplibs.exception.testing import maybe_subtest
# Outers
from ..base.assert_value_change import assert_value_change


# noinspection PyTypeChecker
def assert_mutable_behavior(
    subtests: Any,
    test_class: Any,
    *,
    new_value: Any,
    verbose: bool = True,
    verbose_value_change: bool = True,
    intro: str = "",
) -> None:
    """Assert that the target class correctly enforces mutable state semantics.

    Validates that an instance instantiated with ``mutable=True`` permits in-place state updates via
    ``assert_value_change``.

    Args:
        subtests: The native pytest subtests fixture manager instance.
        test_class: Target class blueprint under test.
        new_value: Candidate raw value to apply to the mutable instance.
        verbose: Enables isolated pytest subtests reporting for this wrapper.
        verbose_value_change: Enables isolated subtests reporting inside the nested ``assert_value_change``.
        intro: Optional prefix string added to the generated subtest identity name.
    """
    subintro = "test_mutable_behavior::"

    # 1. Create mutable instance
    instance = None
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}create_mutable_instance",
        verbose=verbose,
    ):
        try:
            instance = test_class(mutable=True)
        except Exception as exc:
            pytest.fail(f"Failed to create mutable instance for '{test_class.__name__}': {exc}")

        assert instance is not None, (
            f"Instantiating '{getattr(test_class, '__name__', test_class)}' with mutable=True returned None."
        )

    # 1.1 Guard clause: Halt execution if mutable instance creation failed
    if instance is None:
        return

    # 2. Apply new value via shared value change assertion
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}apply_value",
        verbose=verbose,
    ):
        assert_value_change(
            subtests,
            instance,
            value=new_value,
            verbose=verbose_value_change and verbose,
            intro=intro,
        )


_DESIGN_NOTES = """
# assert_mutable_behavior — Mutable State Behavior Gate

## Purpose
Verifies the runtime mutability contract when an object instance is initialized with `mutable=True`.
It guarantees that in-place state updates succeed via property setters.

## Execution Pipeline Steps
1. **Mutable Instantiation & Guard Gate:** Instantiates `test_class(mutable=True)` within a protected
   interception block. Halts execution early via a guard clause if instance creation fails to prevent
   uninitialized attribute access in downstream steps.
2. **In-Place Mutation Intercept:** Delegates value validation, setter invocation, and state update
   verification to `assert_value_change`.

## No Identity Check
An instance cannot change its own identity by a value assignment (`instance.value = x` never rebinds the
caller's variable), so a comparison of `id(instance)` before and after could never fail and proves nothing.

## Pipeline Lifecycle Role
Acts as a behavioral assertion blade within test runners like `assert_simple_object`.
By pairing with `assert_immutable_behavior`, it guarantees full symmetry and contract compliance
across both mutable and immutable execution modes of the framework.
"""
