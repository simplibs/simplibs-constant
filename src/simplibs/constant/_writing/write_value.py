from typing import Any
from simplibs.sentinels import UNSET
# Outers
from ..property_builders.value_helpers._validations import raise_locked_value_error
# Inners
from .commit_changes import commit_changes
from .plan_state import _check_hashable, _is_same
from .write_state import write_state


def write_value(instance, value: Any) -> bool:
    """Write one value into a node: down into its inners and up into its owners.

    Args:
        instance: The atom or composite that is written.
        value: The new value; `None` stands for the default.

    Returns:
        Whether the value of the node changed. Writing the value it already holds does nothing, so
        the inners keep their split.
    """

    value = instance.normalize(value, process_none=True)
    if _is_same(instance._value, value):
        return False

    # A mutable atom with no owner has nothing to plan: check it and store it
    if instance._owner is UNSET and hasattr(instance, "_plan_down") and not hasattr(instance, "_compose"):
        _check_hashable(instance, value)
        if instance._locked:
            raise_locked_value_error(value, instance)
        commit_changes([(instance, value)])
        return True

    pairs: list = []
    instance._plan_down(value, pairs)
    changes = write_state(pairs, validated=instance)
    return any(node is instance for node, _ in changes)


_DESIGN_NOTES = """
# write_value — Write One Value Into a Node

## Purpose
The entry of every single write: the setter of `value` hands the instance and the value here. The value is
normalized (`None` becomes the default), a write of the value the node already holds stops there, and
everything else goes through `plan_state` and `commit_changes` so that it is all or nothing.

## Two Ways
- A mutable atom without an owner has nothing to plan: the value is checked for hashing and for the lock and
  stored directly. This is the common case of a constant, so it is kept short.
- Any other node asks itself for the writes (`_plan_down`: its own value and the values of its inners),
  and `write_state` checks and stores them together. The node itself was normalized already, so it is
  handed over as `validated` and its rule runs once.

## Result
`True` when the value of the node changed. A composite that was asked for a value its inners cannot hold
exactly keeps the value they give (see `plan_state`), so the result can be `False` for a value that differs
from the one stored.
"""
