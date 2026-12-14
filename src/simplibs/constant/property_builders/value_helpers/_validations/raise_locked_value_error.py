from typing import Any, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.sentinels import UNSET


def raise_locked_value_error(
    value: Any,
    instance: Any,
) -> NoReturn:
    """Raise the error for a write to the value of a locked instance.

    Args:
        value: The value that was refused.
        instance: The locked instance (or inner node) where the write occurred.
    """

    # 1. Resolve the root owner's class name
    root = instance
    while getattr(root, "_owner", UNSET) is not UNSET:
        root = root._owner
    class_name = root.__class__.__name__

    # 2. An immutable instance can never change; a locked one can be unlocked
    if getattr(instance, "_is_mutable", True):
        expected = "An unlocked instance."
        problem = f"Instance '{class_name}' is locked and its value cannot be modified."
        how_to_fix = (
            "Unlock the instance before modifying its value.",
            "If a mixin locked the instance, use the unlock of that mixin, for example:",
            "    obj.unlock()",
        )
    else:
        expected = "A mutable instance."
        problem = f"Instance '{class_name}' is immutable and its value cannot be modified."
        how_to_fix = (
            "Create a new instance with the value you need.",
            "Or create the instance as mutable ('mutable=True') if its value has to change.",
        )

    # 3. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALUE_LOCKED_ERROR",
        label="_locked",
        expected=expected,
        value=value,
        problem=problem,
        context=f"{class_name}.value = {value!r}",
        how_to_fix=how_to_fix,
        exception=AttributeError,
    )

_DESIGN_NOTES = """
# raise_locked_value_error — A Locked Instance

## Purpose
The setter checks `_locked` first, so a mixin can lock the instance.

## Immutable Instances
The setter of an immutable instance raises the same card, so `i.value = 3` gives the library's error and
not a bare `AttributeError`. The text then says the instance is immutable and offers no unlock.

## The Sentinel
`UNSET` comes from `simplibs.sentinels`, where it lives; the root walk ends on it.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=AttributeError`, so a plain `except AttributeError`
catches it as well. `error_name` is `CONSTANT_VALUE_LOCKED_ERROR`. The error walks `_owner` to
the root instance so the message names the root object, and `how_to_fix` guides unlocking via
`obj.unlock()`.
"""