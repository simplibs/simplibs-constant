# 🔑 `constant/property_builders` — The `value` Property

**The one property through which an instance is read and written: a getter, a setter that checks the lock and
hands the write on, and the card for a locked instance.**

`property_builders/` builds the `value` property of an [atom class](metadata/README_CONSTANT_ATOM_CLASS.md).
For the instance itself the getter returns `_value` and the setter hands the write to [`write_value`](README_CONSTANT_WRITING.md#write_value).
With a `path` the same property reads and writes an **inner** instance instead: that is how a layer above
(a composite) shows the value of one of its nodes. All three functions are part of the
[shared API](README_CONSTANT_SHARED_API.md), apart from `create_value_setter`.

```python
from simplibs.constant.shared_api import create_value_property, create_value_getter, raise_locked_value_error
```

| Step of a write `instance.value = x` | Done by                                   |
|--------------------------------------|-------------------------------------------|
| 1. the instance is not locked        | the setter; otherwise `raise_locked_value_error` |
| 2. `None` → the default, validation  | `write_value`, through `normalize(x, process_none=True)` |
| 3. the same type and an equal value changes nothing | `write_value` |
| 4. the value can be hashed, the nodes above and below are recalculated and checked, locks are respected | [`plan_state`](README_CONSTANT_WRITING.md#plan_state); a refusal here changes nothing |
| 5. store                             | [`commit_changes`](README_CONSTANT_WRITING.md#commit_changes) |
| 6. the event `set`                   | [`log_value_event`](README_CONSTANT_SETTINGS.md#log_value_event), for every node that really changed |

---

## A note on the lock

`_locked` is a slot of every atom, `False` at the start. `constant` itself never sets it; a mixin (or a
layer above) does, and then every write through `value` raises `CONSTANT_VALUE_LOCKED_ERROR`. The lock is
checked on the instance the write goes through, before anything else, so a refused write is neither
validated nor logged.

An **immutable** instance is refused the same way: its `value` property has a setter that only raises the
card, whose text says the instance is immutable and offers no unlock (so `i.value = 3` gives the error of
the library, not a bare `AttributeError`; the card is still an `AttributeError`).

## A note on the annotations

The getter and the setter are annotated with the type of the constant (`value_type`), and the `doc` of the
property names it, so `help()` and an IDE show the real type.

---

## 🧭 Table of Contents

* [`create_value_property`](#create_value_property)
* [`create_value_getter`](#create_value_getter)
* [`create_value_setter`](#create_value_setter)
* [`raise_locked_value_error`](#raise_locked_value_error)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-property_builders--the-value-property)

---

### `create_value_property`

Creates the `value` property of an instance class.

**Parameters:**
* `meta` (*SimpleMetadataLike*): The metadata of the constant class.
* `mutable` (*bool*, keyword-only, default `True`): Add a setter.
* `path` (*tuple[str, ...] | None*, keyword-only, default `None`): The path to an inner instance; `None`
  for the instance itself.

**Returns:**
* `property`: for an immutable instance the setter only raises `CONSTANT_VALUE_LOCKED_ERROR`; otherwise a working setter.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

age = Age()
age.value = None                   # None resets the instance to its default
age.value                          # -> 0
age.value = "42"                   # -> raises: CONSTANT_VALUE_NOT_OF_TYPE_ERROR — the setter validates

frozen = Age(mutable=False)
frozen.value = 42                  # -> raises: CONSTANT_VALUE_LOCKED_ERROR — an immutable instance takes no write
```

<details>
<summary>🔍 Under the hood</summary>

```python
def create_value_property(
    meta: "SimpleMetadataLike",
    *,
    mutable: bool = True,
    path: Optional[tuple[str, ...]] = None,
) -> property:
    """Create the `value` property of an instance class.

    Args:
        meta: The metadata of the constant class.
        mutable: Add a setter.
        path: Path to an inner instance; `None` for the instance itself.

    Returns:
        A property whose setter always refuses for an immutable instance, otherwise a normal one.
    """

    # 1. The getter
    getter = create_value_getter(meta, path)

    # 2. The text of the property
    doc_string = (
        f"Value of type `{meta.value_type_name}`.\n\n"
        f"Getter returns the value "
        f"{'of this element' if path is None else 'of the inner element'}.\n"
    )

    # 3. Immutable: the setter only gives the error of the library
    if not mutable:
        def immutable_setter(self, value):
            raise_locked_value_error(value, self)

        return property(
            fget=getter,
            fset=immutable_setter,
            doc=doc_string + "The instance is immutable: assigning raises CONSTANT_VALUE_LOCKED_ERROR.",
        )

    # 4. Mutable: add the setter and its description
    setter = create_value_setter(meta, path)
    doc_string += (
        "The setter checks the value and stores it, "
        "and the nodes above and below it follow."
    )

    # 5. The property with a setter
    return property(
        fget=getter,
        fset=setter,
        doc=doc_string,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `create_value_getter`

Creates the getter of the `value` property: `self._value`, or the `value` of the inner instance at `path`
(read with `operator.attrgetter`, so `("address", "city")` reads `self.address.city.value`).

**Parameters:**
* `meta` (*SimpleMetadataLike*): The metadata of the constant class.
* `path` (*PathTuple | None*): The path to an inner instance; `None` for the instance itself.

**Returns:**
* The getter function, annotated with `return: meta.value_type`.

<details>
<summary>🔍 Under the hood</summary>

```python
def create_value_getter(
    meta: "SimpleMetadataLike",
    path: "PathTuple | None",
) -> Callable:
    """Create the getter of the `value` property.

    Args:
        meta: The metadata of the constant class.
        path: Path to an inner instance; `None` for the instance itself.

    Returns:
        A function that returns `_value`, or the `value` of the inner instance.
    """

    # 1. The instance itself: its own `_value`
    if path is None:
        def getter(self: "SimpleInstanceLike") -> Any:
            return self._value
    else:
        # 2. A path: read `.value` of the inner instance
        get_inner_instance = attrgetter(".".join(path))
        def getter(self: "SimpleInstanceLike") -> Any:
            return get_inner_instance(self).value

    # 3. Annotate the return type with the type of the constant
    getter.__annotations__ = {"return": meta.value_type}
    return getter
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `create_value_setter`

Creates the setter of the `value` property: the lock check and the hand-over to
[`write_value`](README_CONSTANT_WRITING.md#write_value), which checks, stores and reports. Only
`create_value_property` calls it; it is not in the shared API.

**Parameters:**
* `meta` (*SimpleMetadataLike*): The metadata of the constant class.
* `path` (*PathTuple | None*, default `None`): The path to an inner instance; `None` for the instance itself.

**Returns:**
* The setter function, annotated with `value: meta.value_type`.

**Raises (when the setter runs):**
* `SimpleRuntimeError` (`CONSTANT_VALUE_LOCKED_ERROR`): The instance is locked.
* The errors of [`normalize`](README_CONSTANT_SIMPLE_CONSTANT.md#normalize) for an invalid value.
* `SimpleRuntimeError` (`CONSTANT_VALUE_NOT_HASHABLE_ERROR`): The value cannot be hashed.
* Whatever the write raises ([`plan_state`](README_CONSTANT_WRITING.md#plan_state)); nothing is stored then.

<details>
<summary>🔍 Under the hood</summary>

```python
def create_value_setter(
    meta: "SimpleMetadataLike",
    path: "PathTuple | None" = None,
) -> Callable:
    """Create the setter of the `value` property.

    Args:
        meta: The metadata of the constant class.
        path: Path to an inner instance; `None` for the instance itself.

    Returns:
        A function that checks the lock and hands the value to the write.
    """

    # 1. The accessor of the inner instance, or `None`
    get_inner = attrgetter(".".join(path)) if path is not None else None

    # 2. The setter: lock check, then the write
    def setter(self: "SimpleInstanceLike", value: Any) -> None:
        if self._locked:
            raise_locked_value_error(value, self)

        instance = get_inner(self) if get_inner is not None else self
        write_value(instance, value)

    # 3. Annotate the value with the type of the constant
    setter.__annotations__ = {"value": meta.value_type, "return": None}
    return setter
```

</details>

💡 A write through a `path` writes the inner instance; the lock that is checked is the one of the instance the
setter belongs to (the owner). Every node that really changed is reported once, with its declared class
(`meta.owner_class`) and the stored value.

[▲ Back to top](#-table-of-contents)

---

### `raise_locked_value_error`

Raises the card for a write to the value of a locked instance. It walks up the `_owner` chain to name the
root instance. The logic lives in the private folder `value_helpers/_validations/`.

**Parameters:**
* `value` (*Any*): The refused value.
* `instance` (*Any*): The locked instance (or inner node) where the write occurred.

**Raises:**
* `SimpleRuntimeError` (`CONSTANT_VALUE_LOCKED_ERROR`, also an `AttributeError`): always.

**Example usage:**
```python
from simplibs.base import SimpleMixin
from simplibs.constant import SimpleConstant

class Lockable(SimpleMixin):
    __slots__ = ()

    def lock(self):
        self._locked = True

class Age(SimpleConstant):
    _type = int
    _default = 0

age = Age(mixins=(Lockable,))
age.lock()
age.value = 42                     # -> raises: CONSTANT_VALUE_LOCKED_ERROR — a locked instance refuses writes
age.value                          # -> 0
```

<details>
<summary>🔍 Under the hood</summary>

```python
def raise_locked_value_error(
    value: Any,
    instance: Any,
) -> NoReturn:
    """Raise the error for a write to the value of a locked instance.

    Args:
        value: The value that was refused.
        instance: The locked instance (or inner node) where the write occurred.
    """

    # 1. Resolve the root owner's class name
    root = instance
    while getattr(root, "_owner", UNSET) is not UNSET:
        root = root._owner
    class_name = root.__class__.__name__

    # 2. An immutable instance can never change; a locked one can be unlocked
    if getattr(instance, "_is_mutable", True):
        expected = "An unlocked instance."
        problem = f"Instance '{class_name}' is locked and its value cannot be modified."
        how_to_fix = (
            "Unlock the instance before modifying its value.",
            "If a mixin locked the instance, use the unlock of that mixin, for example:",
            "    obj.unlock()",
        )
    else:
        expected = "A mutable instance."
        problem = f"Instance '{class_name}' is immutable and its value cannot be modified."
        how_to_fix = (
            "Create a new instance with the value you need.",
            "Or create the instance as mutable ('mutable=True') if its value has to change.",
        )

    # 3. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALUE_LOCKED_ERROR",
        label="_locked",
        expected=expected,
        value=value,
        problem=problem,
        context=f"{class_name}.value = {value!r}",
        how_to_fix=how_to_fix,
        exception=AttributeError,
    )
```

</details>

A locked instance and an immutable one get the same card with a different text. An immutable instance is told so
(`Expected: A mutable instance.`) and gets no advice to unlock, only to create a new instance or a mutable one.
`UNSET` comes from `simplibs.sentinels`, where it lives, so the walk up the `_owner` chain ends at the root
instance and the card names its class.

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                    | Class                | Wraps            | Raised by                                     | When                                     |
|-------------------------------|----------------------|------------------|-----------------------------------------------|------------------------------------------|
| `CONSTANT_VALUE_LOCKED_ERROR` | `SimpleRuntimeError` | `AttributeError` | the setter of `value` (`raise_locked_value_error`) | A write to the value of a locked or an immutable instance. |

[⬅️ Back to main README](../README.md#-property_builders--the-value-property)
