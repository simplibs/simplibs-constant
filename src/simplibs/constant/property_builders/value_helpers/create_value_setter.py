from typing import Any, TYPE_CHECKING, Callable
from operator import attrgetter
# Outers
from ..._writing import write_value
# Inners
from ._validations import raise_locked_value_error
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleMetadataLike, SimpleInstanceLike, PathTuple


def create_value_setter(
    meta: "SimpleMetadataLike",
    path: "PathTuple | None" = None,
) -> Callable:
    """Create the setter of the `value` property.

    Args:
        meta: The metadata of the constant class.
        path: Path to an inner instance; `None` for the instance itself.

    Returns:
        A function that checks the lock, stores the value and logs a real change.
    """

    # 1. The accessor of the inner instance, or `None`
    get_inner = attrgetter(".".join(path)) if path is not None else None

    # 2. The setter: lock check, store (recalculating upwards), log
    def setter(self: "SimpleInstanceLike", value: Any) -> None:
        if self._locked:
            raise_locked_value_error(value, self)

        instance = get_inner(self) if get_inner is not None else self
        write_value(instance, value)

    setter.__annotations__ = {"value": meta.value_type, "return": None}
    return setter


_DESIGN_NOTES = """
# create_value_setter — Writing the Value

## Purpose
The setter refuses a locked instance (the lock of the instance the setter belongs to, so for an inner
element the lock of its owner), and hands the value to `write_value` for the instance, or for the inner
element when the setter has a path. Everything else, the checks, the recalculation of the composites
and the report of the changes, is done by the write (`_writing`).

## What Is Logged
`write_value` reports a `set` event for every node that really changed, inner ones and owners included,
with the value that was stored and the declared class `meta.owner_class`. A write of the value the instance
already holds changes nothing and logs nothing. If the hook raises, the values are already stored: the
hook is a notification.

## Shared API
`raise_locked_value_error` and `log_value_event` are part of `shared_api`, so the layers above raise
the same error and log the same events.
"""