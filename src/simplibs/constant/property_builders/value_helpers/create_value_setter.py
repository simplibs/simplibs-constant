from typing import Any, TYPE_CHECKING, Callable
from operator import attrgetter
# Outers
from ...settings.log_value_event import log_value_event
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
        changed = instance._root_value_setter(value, recalculate_up=True)

        if changed and path is None:
            log_value_event(meta.owner_class, instance._value, event="set")

    # 3. Annotate the value with the type of the constant
    setter.__annotations__ = {"value": meta.value_type, "return": None}
    return setter


_DESIGN_NOTES = """
# create_value_setter — Writing the Value

## Purpose
The setter refuses a locked instance, passes the instance to `raise_locked_value_error`, hands
the value to `_root_value_setter` of the instance (or of the inner one) and, when the value really
changed, logs a `set` event for a root instance.

## What Is Logged
Only a real change is logged, with the value that was stored (after `normalize`: `None` becomes the default)
and the declared class `meta.owner_class`. A write of the value the instance already holds changes nothing
and logs nothing. If the hook raises, the value is already stored: the hook is a notification.

## `recalculate_up=True`
The setter always asks for a recalculation of the owner. A constant has no owner, so for it the call
changes nothing.

## Shared API
`raise_locked_value_error` and `log_value_event` are part of `shared_api`, so the layers above raise
the same error and log the same events.
"""