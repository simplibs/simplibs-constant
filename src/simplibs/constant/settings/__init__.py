from typing import Any, Callable

on_value_change: Callable[[type, Any, str], None] | None = None
"""The hook of the user: `on_value_change(cls, value, event)`; `None` switches it off."""

__all__ = ["on_value_change"]


_DESIGN_NOTES = """
# Settings Sub-Package

## Purpose
The switches of the constant layer.

## Internal Components Registry

| Component         | Type     | Description                                                      |
| :---------------- | :------- | :--------------------------------------------------------------- |
| `on_value_change` | Variable | The hook of the user: `settings.on_value_change = fn`.           |
| `log_value_event` | Module   | The function that logs a value event and calls the hook.         |

## The Hook Lives Here
The hook is the public name `simplibs.constant.settings.on_value_change`. The package defines it and
imports nothing, so `log_value_event` can read it without a cycle. Assign to it on the package:
`settings.on_value_change = fn`. Assigning to a copy of the name in another module has no effect.

## What the Hook Gets
`fn(cls, value, event)`: the declared constant class (not a generated instance class), the value that was
stored (after `normalize`), and the event name (`"set"`). The hook runs only for a real change of the
value, after the value was stored. An exception from the hook leaves the setter, but the value is already
stored: the hook is a notification, not a gate.

## Logging
The logger is named `simplibs.constant`, so it follows the package. A debug line is written for each
event only when DEBUG is enabled for it.
"""
