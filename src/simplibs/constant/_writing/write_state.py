from typing import Any
# Inners
from .commit_changes import commit_changes
from .plan_state import plan_state


def write_state(pairs: list, *, log: bool = True, validated: Any = None) -> list:
    """Write several nodes at once: all of it happens, or nothing.

    Args:
        pairs: `(instance, value)` pairs, see `plan_state`.
        log: Report the changes to `settings.on_value_change`.
        validated: See `plan_state`.

    Returns:
        The changes that were stored.
    """
    changes = plan_state(pairs, validated=validated)
    commit_changes(changes, log=log)
    return changes


_DESIGN_NOTES = """
# write_state — Several Writes as One

## Purpose
Writes several nodes at once with the guarantee of all or nothing: `plan_state` checks all of them, and only
when that passes `commit_changes` stores them. A refused value, a locked node or a function of a composite
that raises leaves the whole tree as it was.

## Who Uses It
`write_value` for one node together with its inners and owners, and the layers above for their bulk writes
(restoring a state, loading values). The pairs of a composite always come together with the pairs of its
inners, made by `_plan_down` of the node; a composite alone would only be given the value its inners give.

## Result
The changes that were stored, the deepest first, so the caller can tell which nodes really changed.
"""
