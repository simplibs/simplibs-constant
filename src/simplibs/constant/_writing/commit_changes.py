# Outers
from ..settings.log_value_event import log_value_event


def commit_changes(changes: list, *, log: bool = True) -> None:
    """Store planned changes and report each of them.

    Args:
        changes: The `(instance, value)` pairs returned by `plan_state`.
        log: Report the changes to `settings.on_value_change`.
    """

    # 1. Store everything first, so that a hook sees the finished tree
    for instance, value in changes:
        instance._value = value

    # 2. Report every changed node
    if log:
        for instance, value in changes:
            log_value_event(instance.meta.owner_class, value, event="set")


_DESIGN_NOTES = """
# commit_changes — Store What Was Planned

## Purpose
The second phase of a write. It takes the changes of `plan_state`, which were all checked, and stores them.
It cannot fail on a value: assigning a slot does not check anything.

## Order
All values are stored first and only then reported, so a hook that reads the tree sees the finished state,
never a half-written one. The report is one `set` event per changed node, the deepest first, with the
declared class and the value that was stored.

## A Hook That Raises
The values are already stored when the hook runs. The hook is a notification: its exception goes through,
and it does not undo the write.
"""
