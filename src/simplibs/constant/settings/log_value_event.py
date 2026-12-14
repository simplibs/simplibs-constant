import logging
from typing import Any
# Outers
from .. import settings

_logger = logging.getLogger("simplibs.constant")


def log_value_event(
    cls: type,
    value: Any,
    event: str,
) -> None:
    """Log a value event and call the user's hook.

    Args:
        cls: The declared constant class whose value changed.
        value: The value that was stored.
        event: Name of the event, for example `set`.
    """

    # 1. A debug line, only when it is enabled
    if _logger.isEnabledFor(logging.DEBUG):
        _logger.debug(
            "[%s] %s = %r",
            event,
            cls.__name__,
            value,
        )

    # 2. The hook of the user, read when the event happens
    hook = settings.on_value_change
    if hook is not None:
        hook(cls, value, event)


_DESIGN_NOTES = """
# log_value_event — The Log of Value Changes

## Purpose
The setter calls it after a real change of the value was stored. The logger is called
`simplibs.constant`, and `settings.on_value_change` is the hook of the user.

## The Hook Is Read at Call Time
The module reads `settings.on_value_change` when an event happens, so assigning it later (or in a test)
takes effect at once. The hook gets the declared class and the stored value; an exception from it
leaves the setter after the value was stored.

## Shared API
Part of `shared_api`, so the layers above log through the same function and the same hook.
"""
