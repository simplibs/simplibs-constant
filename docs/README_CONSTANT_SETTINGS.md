# 📣 `constant/settings` — The Log of Value Changes

**One logger and one hook: what happens after the value of an instance has been set.**

`settings/` holds the hook `on_value_change` and one function, `log_value_event`. Every time the `value` of
an instance really changes, the setter calls `log_value_event`, which writes a debug line to the logger
`simplibs.constant` and calls the hook, if one is set. The hook lives in the package itself, so you set it
as an attribute of `settings`.

```python
from simplibs.constant import settings
```

---

## A note on the two ways to listen

| You want to … | Use |
|---|---|
| see the changes in a log | the standard `logging` of Python: set the logger `simplibs.constant` to `DEBUG` |
| react to a change in code | assign a function to `settings.on_value_change` |

The debug line is formatted only when the logger is enabled for `DEBUG`, so a program that does not listen
pays one level check per write. The hook is read when the event happens, so it can be set or reset at any
time; `None` switches it off.

## A note on what is logged

Only a **real change** through the `value` property of an instance is an event: its name is `set`, the class
handed over is the **declared** class (`Age`, not the `AgeInstance` that is built from it) and the value is the
one that was **stored**, after normalization (so an assigned `None`, which resets the instance, is logged as the
default). A write of a value equal to the current one stores nothing and is not logged. A write that is refused
(a locked or immutable instance, an invalid value) raises before the event, so it is not logged either.

When one write changes several nodes (an atom and the composites that hold it, a composite and its inners), **every
node that really changed** is reported once, the deepest first, and only after **all** of them were stored, so a
hook that reads the tree sees the finished state.

The hook runs **after** the values were stored. An exception raised by the hook surfaces from the assignment, but
the new values are already in the instance.

---

## 🧭 Table of Contents

* [`log_value_event`](#log_value_event)
* [`on_value_change`](#on_value_change)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-settings--the-log-of-value-changes)

---

### `log_value_event`

Logs a value event and calls the user's hook. The write ([`commit_changes`](README_CONSTANT_WRITING.md#commit_changes)) calls it; a layer built
on `constant` calls it for its own events (it is part of the [shared API](README_CONSTANT_SHARED_API.md)).

**Parameters:**
* `cls` (*type*): The declared class whose value changed (`meta.owner_class`).
* `value` (*Any*): The value that was stored.
* `event` (*str*): The name of the event, for example `set`.

**Returns:**
* `None`.

**Raises:**
* Nothing of its own; an exception raised by the hook surfaces unchanged — after the value was stored.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant import settings

class Age(SimpleConstant):
    _type = int
    _default = 0

seen = []
settings.on_value_change = lambda cls, value, event: seen.append((cls.__name__, value, event))

age = Age()
age.value = 42
seen                                       # -> [('Age', 42, 'set')]
settings.on_value_change = None
```

<details>
<summary>🔍 Under the hood</summary>

```python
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
```

</details>

💡 The logger name is `simplibs.constant`, so `logging.getLogger("simplibs.constant").setLevel(logging.DEBUG)`
shows the events of this library. A logger named `simplibs` above it would collect those of every simplibs library
that logs under this prefix.

[▲ Back to top](#-table-of-contents)

---

### `on_value_change`

The hook of the user: a module attribute that holds a function or `None`.

**Type:** `Callable[[type, Any, str], None] | None`

**Value:** `None` (no hook).

**Where it is used:** `log_value_event` calls it with the declared class, the stored value and the name of the event.
It lives in `settings/__init__.py`.
There is one hook per process, not one per class; a hook that cares about one class checks `cls` itself.

**Under the hood:**
```python
on_value_change: Callable[[type, Any, str], None] | None = None
```

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

It raises no cards of its own: an exception raised by the hook surfaces unchanged.

[⬅️ Back to main README](../README.md#-settings--the-log-of-value-changes)
