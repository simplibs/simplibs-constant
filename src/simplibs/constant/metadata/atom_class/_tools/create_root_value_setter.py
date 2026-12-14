from typing import Any, TYPE_CHECKING, Callable
from simplibs.sentinels import UNSET
# Outers
from .._validations import raise_value_not_hashable_error
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleMetadataLike, SimpleInstanceLike


def create_root_value_setter(
    meta: "SimpleMetadataLike",
    base_class_name: str,
) -> Callable:
    """Create `_root_value_setter`, the method that stores a value in an instance.

    Args:
        meta: The metadata of the constant class.
        base_class_name: Name of the generated class, for the qualified name.

    Returns:
        A method that normalizes the value, stores it, recalculates the owner and tells whether
        the value changed.
    """

    # 1. The method
    def _root_value_setter(
        self: "SimpleInstanceLike",
        value: Any,
        recalculate_up: bool = True,
    ) -> bool:
        # 1.1 What would be stored
        new_value = self.normalize(value, process_none=True)

        # 1.2 Only a hashable value is stored
        try:
            hash(new_value)
        except Exception as error:
            raise_value_not_hashable_error(meta.owner_class, new_value, error)

        # 1.3 The same type and an equal value is no change (`True` is not `1`)
        old_value = self._value
        try:
            unchanged = type(old_value) is type(new_value) and old_value == new_value
        except Exception:
            unchanged = False
        if unchanged:
            return False

        # 1.4 Store, and let the owner recalculate
        self._value = new_value
        if recalculate_up and self._owner is not UNSET:
            self._owner._recalculate_self()
        return True

    # 2. Give it the name of a method of the generated class
    _root_value_setter.__name__ = "_root_value_setter"
    _root_value_setter.__qualname__ = f"{base_class_name}._root_value_setter"
    _root_value_setter.__annotations__ = {
        "value": Any,
        "recalculate_up": bool,
        "return": bool,
    }

    # 3. The method
    return _root_value_setter


_DESIGN_NOTES = """
# create_root_value_setter — Storing the Value

## Purpose
Makes the one method that puts a value into an instance: normalize, check it can be hashed, compare
with the stored one, store, let the owner recalculate. It returns whether the value changed, so the
setter of the property can log a real change only.

## Hashable Values Only
The value after `normalize` is hashed before it is stored (`CONSTANT_VALUE_NOT_HASHABLE_ERROR`). The
instance keeps the object it is given, and an object that cannot be hashed can be changed in place
later, behind the rule and the log. `normalize`, `validate` and `is_valid` of the class stay free.

## Type-Aware Comparison
A value counts as unchanged only when it has the same type and compares equal, so `True` replaces `1`
(Python treats `bool` as an `int`: such a value is accepted by the type `int`, and it is the value
that is stored). `-0.0` and `0.0` have the same type and compare equal, so they are the same value.
An error inside `==` means "changed": a value that cannot be compared is stored.

## Return Value
`True` when the value was stored, `False` when it was unchanged. A layer above may ignore it.
"""
