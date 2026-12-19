from copy import deepcopy


def copy_atom(self, source, memo: dict | None) -> None:
    """Take over the value and the lock of `source` (`_copy_values` of an atom)."""
    self._value = source._value if memo is None else deepcopy(source._value, memo)
    self._locked = source._locked


_DESIGN_NOTES = """
# copy_atom — `_copy_values` of an Atom

## Purpose
The hook that `simplibs-base` calls when an instance is copied: the new instance takes over the value and
the lock of the source. The owner is not taken over; a copy starts without one.

## Shallow and Deep
With `memo=None` (a shallow copy) the value is shared, as it is for any shallow copy. With a memo (a deep
copy) the value is copied through the memo, so a value shared inside the copied tree stays shared in the copy.
"""
