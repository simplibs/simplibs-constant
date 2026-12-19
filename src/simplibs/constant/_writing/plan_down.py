from typing import Any


def plan_down(self, value: Any, pairs: list) -> None:
    """Add the write of an atom to the list of requested writes (`_plan_down` of an atom)."""
    pairs.append((self, value))


_DESIGN_NOTES = """
# plan_down — `_plan_down` of an Atom

## Purpose
Every node can tell what a write of a value into it means for the nodes below it. For an atom that is just
itself: the pair `(node, value)`. A composite (in the object layer) adds its own pair and the pairs of its
inners, split by `_decompose`.

## Why It Is a Method of the Node
The write in this layer must know nothing about composites. It asks a node for its writes and gets a flat
list, whatever the node is made of.
"""
