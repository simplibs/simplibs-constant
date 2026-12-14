import pytest
from typing import Any
from simplibs.exception.testing import maybe_subtest


# noinspection PyTypeChecker
def assert_value_change(
    subtests: Any,
    instance: Any,
    *,
    value: Any,
    verbose: bool = True,
    intro: str = "",
) -> Any:
    """Assert that a value of an instance changes correctly.

    Validates the candidate value against the schema of the instance, ensures it differs from the
    current state, applies the new value via the property setter, and verifies that the updated
    state matches expectations.

    Args:
        subtests: The native pytest subtests fixture manager instance.
        instance: The instance under test.
        value: The new raw value to apply.
        verbose: Enables isolated pytest subtests reporting.
        intro: Optional prefix string added to the generated subtest identity name.

    Returns:
        The validated, newly applied raw value.
    """
    subintro = "assert_value_change::"

    # 1. The current value, for the change assertions
    old_value = instance.value

    # 2. Validate new value against the schema
    is_valid = False
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}validate_new_value",
        verbose=verbose,
    ):
        is_valid = instance.validate(value, return_bool=True)
        if not is_valid:
            pytest.fail(
                f"Value '{value}' is invalid for '{instance.meta.name_snake}'."
            )

    # 2.1 Guard clause: Halt execution if the value is invalid to prevent invalid setter mutations
    if not is_valid:
        return None

    # 3. Ensure the new value differs from the current state
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}not_original",
        verbose=verbose,
    ):
        if value == old_value:
            pytest.fail(
                f"New value must differ from current state value ({old_value!r})."
            )

    # 3.1 Guard clause: Halt execution if the value is unchanged to prevent redundant setter calls
    if value == old_value:
        return None

    # 4. Apply new value via setter
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}apply_value",
        verbose=verbose,
    ):
        try:
            instance.value = value
        except Exception as exc:
            pytest.fail(f"Failed to apply new value to '{instance.meta.name_snake}': {exc}")

    # 5. Ensure value actually changed and matches expected state
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}value_changed",
        verbose=verbose,
    ):
        if instance.value != value:
            pytest.fail(
                f"Value did not change on '{instance.meta.name_snake}': "
                f"expected {value!r}, got {instance.value!r}."
            )

    return value


_DESIGN_NOTES = """
# assert_value_change — Value Mutation Assertion

## Purpose
Checks that the value of an instance can be changed: the schema pre-validation, a state-diff sanity
check, the property setter and the verification after the mutation, in one call.

## Execution Matrix & Pipeline Steps
1. **Current Value:** Reads `instance.value`, to compare with it afterwards.
2. **Schema Pre-Validation & Guard Gate:** Executes `instance.validate(value, return_bool=True)`
   to guarantee the value is valid before mutating state, terminating early if validation fails.
3. **Difference Assertion & Guard Gate:** Confirms `value != old_value` upfront to prevent
   false-positive no-op assignment passes, guarded by an early exit.
4. **Setter Invocation:** Applies `instance.value = value` inside a protected interception block.
5. **State Verification:** Asserts that `instance.value == value` to guarantee state persistence.

## Downstream Role
Returns the validated `value`, so a layer above can chain value changes and verify how a change spreads.
It acts on the instance it is given. A layer above that tests an inner value passes that inner
instance itself.
"""
