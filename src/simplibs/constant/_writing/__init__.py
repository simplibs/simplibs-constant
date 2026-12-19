from .commit_changes import commit_changes
from .copy_atom import copy_atom
from .plan_down import plan_down
from .plan_state import plan_state
from .rule_declared import rule_declared
from .write_state import write_state
from .write_value import write_value

__all__ = [
    "commit_changes",
    "copy_atom",
    "plan_down",
    "plan_state",
    "rule_declared",
    "write_state",
    "write_value",
]


_DESIGN_NOTES = """
# _writing — The One Way a Value Gets Into an Instance

Every write runs in two phases. `plan_state` normalizes and validates the given values, recalculates
the composites above and below them and checks locks. Nothing is stored until all of it has passed;
`commit_changes` then stores the changed nodes.

A composite node provides `_plan_down` (its value and the values of its inners) and `_compose` (its
value calculated from the inners). An atom provides only `_plan_down`, so this layer needs to know
nothing about the object layer.
"""
