from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def raise_value_not_hashable_error(
    owner_class: "SimpleClassLike",
    value: Any,
    original_exception: Exception,
) -> NoReturn:
    """Raise the error for a value that an instance cannot hold because it cannot be hashed.

    Args:
        owner_class: The constant class of the instance.
        value: The value that was refused.
        original_exception: What `hash` raised.
    """

    # 1. The facts for the message
    class_name = owner_class.__name__

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALUE_NOT_HASHABLE_ERROR",
        label="value",
        value=value,
        expected="A hashable value (int, str, tuple, frozenset, ...).",
        problem=(
            f"A value of type '{type(value).__name__}' cannot be hashed, "
            f"so an instance of '{class_name}' cannot hold it."
        ),
        context=f"{class_name}.value = {value!r}",
        how_to_fix=(
            "Use an immutable value: a tuple instead of a list, a frozenset instead of a set.",
            "A value that cannot be hashed is a mutable one; the instance keeps the very object it receives, "
            "so a later change of it would change the value without any check.",
            "The class itself accepts such values in 'validate', 'is_valid' and 'normalize'.",
        ),
        exception=TypeError,
    ) from original_exception


_DESIGN_NOTES = """
# raise_value_not_hashable_error — A Value That Cannot Be Hashed

## Purpose
An instance stores the object it is given. If that object could be changed in place, the stored value
could change without the setter, the rule or the log noticing. Requiring a hashable value keeps the
stored value stable. The check is made on the value after `normalize`, in the setter of the instance
only: the class stays free (`validate`, `is_valid` and `normalize` do not need hashing).

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as well.
`error_name` is `CONSTANT_VALUE_NOT_HASHABLE_ERROR`; the error from `hash` is chained.
"""
