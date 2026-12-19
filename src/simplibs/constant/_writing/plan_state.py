from typing import Any
from simplibs.sentinels import UNSET
# Outers
from ..metadata.atom_class._validations import raise_value_not_hashable_error
from ..property_builders.value_helpers._validations import raise_locked_value_error
# Inners
from .rule_declared import rule_declared


def plan_state(pairs: list, *, validated: Any = None) -> list:
    """Check a set of writes as a whole and return the changes they make.

    Args:
        pairs: `(instance, value)` pairs, at most one per instance. `None` stands for the default.
            The pairs of a composite come together with the pairs of its inners (see `_plan_down`):
            what the inners say is the value of the composite.
        validated: An instance whose value the caller has already passed through `normalize`.

    Returns:
        The `(instance, value)` pairs of the nodes that really change, the deepest first.

    Raises:
        SimpleBaseError: A value is refused, a composite calculates a value that its type or rule
            refuses, or a node is locked. Nothing has been stored.
    """

    # 1. Normalize and validate what was asked for
    requested = {}
    for instance, value in pairs:
        new_value = value if instance is validated else instance.normalize(value, process_none=True)
        _check_hashable(instance, new_value)
        requested[id(instance)] = (instance, new_value)

    # 2. The requested nodes and everything above them
    involved = {}
    for instance, _ in requested.values():
        node = instance
        while node is not UNSET and id(node) not in involved:
            involved[id(node)] = node
            node = node._owner

    # 3. From the deepest node up, so that a composite sees the new values of its inners
    planned: dict[int, tuple] = {}
    for node in sorted(involved.values(), key=_depth, reverse=True):
        asked = requested.get(id(node))
        compose = getattr(node, "_compose", None)

        if compose is None:
            new_value = requested[id(node)][1]
        else:
            # 3.1 A composite holds what its logic calculates from the inners
            outcome, inner_changed = compose(planned)
            if asked is None and not inner_changed:
                continue
            new_value = outcome

            # 3.2 The calculated value passes the type and, when the class has one, the rule
            if not _is_same(node._value, new_value) and not (asked and _is_same(asked[1], new_value)):
                _check_result(node, new_value)

        # 3.3 A change of a locked node is refused, and so is a write that was asked for
        if _is_same(node._value, new_value):
            if asked and node._locked:
                raise_locked_value_error(new_value, node)
            continue
        if node._locked:
            raise_locked_value_error(new_value, node)
        planned[id(node)] = (node, new_value)

    return list(planned.values())


def _depth(node) -> int:
    depth = 0
    while node._owner is not UNSET:
        node = node._owner
        depth += 1
    return depth


def _check_result(node, value: Any) -> None:
    """The value a composite calculated has to be of its type, and to pass its rule if it has one."""
    if rule_declared(node.meta.owner_class):
        node.validate(value)
    else:
        node.validate_type(value)
    _check_hashable(node, value)


def _check_hashable(instance, value: Any) -> None:
    try:
        hash(value)
    except Exception as error:
        raise_value_not_hashable_error(instance.meta.owner_class, value, error)


def _is_same(old_value: Any, new_value: Any) -> bool:
    """Same type and equal; a change of the type alone is a change."""
    try:
        return type(old_value) is type(new_value) and bool(old_value == new_value)
    except Exception:
        return False


_DESIGN_NOTES = """
# plan_state — Check Everything, Store Nothing

## Purpose
Takes the writes that are asked for and answers with the changes they make, or raises. It stores nothing, so
a refused write leaves the whole tree as it was. This is the only place where the values of a write are checked.

## What It Checks
1. Every asked value passes `normalize` (type and rule of its node) and is hashable.
2. Every composite above or below the asked nodes calculates its value from the inners as they will be.
   The calculated value has to be of the type of the composite, and to pass its `_validate` when the class
   declares one (see `rule_declared`). A class without a rule pays only for the check of the type.
3. A locked node refuses a change, and refuses a write that was asked for even when the value is the same.

## What It Trusts
The functions `_logic` and `_decompose` of the author. They were run on the defaults when the class was
made, and the inners check what `_decompose` hands them. A function that raises on some value raises here,
before anything is stored, and the exception goes through.

## The Value of a Composite Is What the Inners Say
A composite never keeps a value that its inners do not give. When the asked value cannot be split exactly
(`_decompose` rounds), the composite holds the value the logic calculates from the parts it was split into:
`area.value = 31` can read back `30`. The value that was asked for is checked as an input and then replaced
by the calculated one. Because of that the pairs of a composite always come together with the pairs of its
inners; `_plan_down` of the node makes them.

## Order
The nodes are processed from the deepest up, so that a composite sees the new values of its inners. The
result lists the changes in that order, the deepest first.
"""
