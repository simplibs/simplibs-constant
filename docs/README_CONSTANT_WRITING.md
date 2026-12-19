# ✍️ `constant/_writing` — The Write of a Value

**Every value that gets into an instance goes through the same two phases: first everything is checked, then it
is stored. A refused write changes nothing.**

`_writing/` is the one place that stores a value. The setter of [`value`](README_CONSTANT_PROPERTY_BUILDERS.md)
hands the write to `write_value`; the layers above (a composite, the mixins) use `write_value` and `write_state`
through the [shared API](README_CONSTANT_SHARED_API.md). The folder starts with an underscore, so it is internal:
its four main functions are imported from `shared_api`.

```python
from simplibs.constant.shared_api import write_value, write_state, plan_state, commit_changes
```

```
write_value(node, x)
   │  normalize x (type, rule) — `None` is the default; the same value stops here
   ▼
node._plan_down(x, pairs)      the writes x means: the node, and the nodes below it
   ▼
plan_state(pairs)              checks all of it, stores nothing
   │  · every asked value: type, rule, hashable
   │  · every composite above and below: its value calculated from its parts
   │  · locks
   ▼
commit_changes(changes)        stores everything, then reports every changed node
```

---

## A note on what is trusted

The library checks **values** and trusts **functions**. A class is made once, and the metadata check what can be
checked then: the structure, the types and the functions on the default value. For a value that comes later:

| Checked on every write                                              | Trusted                                              |
|---------------------------------------------------------------------|------------------------------------------------------|
| the asked value: type, rule, hashable                               | `_logic` and `_decompose` of a composite (a layer above) |
| what `_decompose` hands each inner node: its type and its rule      | that they work for every value the parts can hold   |
| the value a composite calculates: its type, and its rule when the class **declares** one | |
| the locks                                                           |                                                      |

A function that raises for some value raises here too, **before** anything is stored, and the exception goes
through. A function of a composite is expected to work for every value its parts accept: it is the contract of the
layer above, and the rules of the inner nodes are what makes it hold (a part that must not be `0` should say so in
its `_validate`).

## A note on what a composite holds

A composite never keeps a value its parts do not give. When a value is written to it, it is split into the parts,
the parts are checked, and the composite then holds **what its logic calculates from the parts**. Usually that is
the value that was written. When the split is not exact (`_decompose` rounds), it is the nearest value the parts
can hold: a composite that splits a value into three equal whole parts and was given `7` splits it into
`2, 2, 2` and holds `6`. The value that was written is checked as an input and then replaced by the calculated one.

Because of that the writes of a composite always come together with the writes of its parts; `_plan_down` of the
node makes them. A composite alone would only be given back the value its parts hold.

## A note on the rule of a composite

The rule `_validate` of a composite is applied to the value it **calculates**, but only when the class declares one
(see [`rule_declared`](#rule_declared)); a class without a rule of its own pays only for the check of the type. So a
rule such as "the value must be positive" holds when someone changes one of the parts, too, and a write that would
break it is refused with nothing stored.

## A note on the lock

A locked node refuses a **change**, and also a write that was asked for with the same value. A composite that is
locked refuses to be recalculated, so a write to one of its parts is refused as a whole.

---

## 🧭 Table of Contents

* [`write_value`](#write_value)
* [`write_state`](#write_state)
* [`plan_state`](#plan_state)
* [`commit_changes`](#commit_changes)
* [`plan_down` and `copy_atom`](#plan_down-and-copy_atom)
* [`rule_declared`](#rule_declared)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-_writing--the-write-of-a-value)

---

### `write_value`

Writes one value into one node: into the node, down into its inners and up into its owners.

**Parameters:**
* `instance` (*Any*): The atom or composite that is written.
* `value` (*Any*): The new value; `None` stands for the default.

**Returns:**
* `True` when the value of the node changed. Writing the value it already holds does nothing (the inners keep
  their split), so the answer is `False`. The same holds for a composite whose parts give the value it already holds.

**Raises:**
* The errors of [`plan_state`](#plan_state); nothing is stored then.

**Example usage:**
```python
from simplibs.constant import create_constant_class
from simplibs.constant.shared_api import write_value

Age = create_constant_class("Age", 0, int, validate=lambda value: 0 <= value <= 150)

age = Age()
write_value(age, 42)               # -> True
write_value(age, 42)               # -> False: nothing to do
write_value(age, 200)              # -> raises: CONSTANT_VALIDATE_REJECTED_VALUE_ERROR
age.value                          # -> 42
```

<details>
<summary>🔍 Under the hood</summary>

```python
def write_value(instance, value: Any) -> bool:
    value = instance.normalize(value, process_none=True)
    if _is_same(instance._value, value):
        return False

    # A mutable atom with no owner has nothing to plan: check it and store it
    if instance._owner is UNSET and hasattr(instance, "_plan_down") and not hasattr(instance, "_compose"):
        _check_hashable(instance, value)
        if instance._locked:
            raise_locked_value_error(value, instance)
        commit_changes([(instance, value)])
        return True

    pairs = []
    instance._plan_down(value, pairs)
    changes = write_state(pairs, validated=instance)
    return any(node is instance for node, _ in changes)
```

</details>

💡 The common case, a constant with no owner, takes the short way. Every other node asks itself for the writes
(`_plan_down`) and goes through `write_state`; the node itself was normalized already, so its rule runs once.

[▲ Back to top](#-table-of-contents)

---

### `write_state`

Writes several nodes at once, all or nothing: `plan_state` checks all of them, and only then `commit_changes`
stores them.

**Parameters:**
* `pairs` (*list*): `(instance, value)` pairs, at most one per instance. The pairs of a composite come together
  with the pairs of its inners (`_plan_down` makes them).
* `log` (*bool*, keyword-only, default `True`): Report the changes to `settings.on_value_change`.
* `validated` (*Any*, keyword-only, default `None`): An instance whose value the caller has already passed through
  `normalize`.

**Returns:**
* The `(instance, value)` pairs that were stored, the deepest first.

**Raises:**
* The errors of [`plan_state`](#plan_state); nothing is stored then.

**Example usage:**
```python
from simplibs.constant import create_constant_class
from simplibs.constant.shared_api import write_state

Even = create_constant_class("Even", 2, int, validate=lambda value: value % 2 == 0)

first, second = Even(), Even()
write_state([(first, 4), (second, 6)])      # -> [(first, 4), (second, 6)]
write_state([(first, 8), (second, 7)])      # -> raises: CONSTANT_VALIDATE_REJECTED_VALUE_ERROR
(first.value, second.value)                 # -> (4, 6): the 8 was not stored either
```

<details>
<summary>🔍 Under the hood</summary>

```python
def write_state(pairs: list, *, log: bool = True, validated: Any = None) -> list:
    changes = plan_state(pairs, validated=validated)
    commit_changes(changes, log=log)
    return changes
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `plan_state`

Checks a set of writes as a whole and returns the changes they make. **It stores nothing**, so it can raise at any
point and leave the tree as it was.

**Parameters:**
* `pairs` (*list*): `(instance, value)` pairs, at most one per instance. `None` stands for the default.
* `validated` (*Any*, keyword-only, default `None`): An instance whose value the caller has already normalized.

**Returns:**
* The `(instance, value)` pairs of the nodes that really change, the deepest first.

**Raises:**
* `SimpleRuntimeError` — the errors of [`normalize`](README_CONSTANT_SIMPLE_CONSTANT.md#normalize) for an asked value;
  `CONSTANT_VALUE_NOT_HASHABLE_ERROR` for a value that cannot be hashed; `CONSTANT_VALUE_NOT_OF_TYPE_ERROR` or the
  rejection of the rule for the value a composite calculates; `CONSTANT_VALUE_LOCKED_ERROR` for a locked node.
* Whatever a function of a composite raises (see [the note on trust](#a-note-on-what-is-trusted)).

**How it works:**
1. Every asked value passes `normalize` (type and rule) and the check for hashing.
2. The nodes involved are the asked ones and everything above them (the chain of `_owner`).
3. They are processed from the deepest up, so that a composite sees the new values of its parts. An atom takes the
   asked value. A composite asks itself (`_compose`) for the value its logic calculates; when neither it was asked
   for nor any of its parts changed, it is left alone.
4. The calculated value has to be of the type of the composite, and to pass its rule when the class declares one.
   A value that was asked for and equals the calculated one was already checked, so it is not checked twice.
5. A change of a locked node is refused, and so is a write that was asked for with the same value.

[▲ Back to top](#-table-of-contents)

---

### `commit_changes`

Stores planned changes and reports each of them. It cannot fail on a value, because assigning a slot checks nothing.

**Parameters:**
* `changes` (*list*): The `(instance, value)` pairs that `plan_state` returned.
* `log` (*bool*, keyword-only, default `True`): Report the changes to `settings.on_value_change`.

**Returns:**
* Nothing.

**Example usage:**
```python
from simplibs.constant import create_constant_class, settings
from simplibs.constant.shared_api import commit_changes

Age = create_constant_class("Age", 0, int)
settings.on_value_change = lambda cls, value, event: print(cls.__name__, value, event)

age = Age()
commit_changes([(age, 7)])          # prints: Age 7 set
age.value                           # -> 7
```

<details>
<summary>🔍 Under the hood</summary>

```python
def commit_changes(changes: list, *, log: bool = True) -> None:
    # 1. Store everything first, so that a hook sees the finished tree
    for instance, value in changes:
        instance._value = value

    # 2. Report every changed node
    if log:
        for instance, value in changes:
            log_value_event(instance.meta.owner_class, value, event="set")
```

</details>

💡 The values are all stored before the first report, so a hook never sees a half-written tree. If the hook
raises, the values are already stored: the hook is a notification and does not undo the write.

[▲ Back to top](#-table-of-contents)

---

### `plan_down` and `copy_atom`

Two small functions that are put into the atom class as methods
([`make_atom_class`](metadata/README_CONSTANT_ATOM_CLASS.md#the-hooks-_plan_down-and-_copy_values)).

| Function     | Method         | What it does                                                                        |
|--------------|----------------|--------------------------------------------------------------------------------------|
| `plan_down`  | `_plan_down`   | Adds `(self, value)` to the list. A composite of a layer above adds its own pair and the pairs of its inners. |
| `copy_atom`  | `_copy_values` | Takes over the value and the lock of the source when an instance is copied; a deep copy copies the value through the `memo`. The owner is not taken over. |

They are the hooks that make the write independent of what a node is made of: it asks a node for its writes and
gets a flat list, whether the node is an atom or a tree.

[▲ Back to top](#-table-of-contents)

---

### `rule_declared`

Tells whether a class declares a rule `_validate` of its own (a parent's counts as well). The write uses it to
decide whether the value a composite calculates has to pass a rule, or only the check of the type.

**Parameters:**
* `owner_class` (*type*): The declared constant or composite class.

**Returns:**
* `True` when `_validate` is defined by the author of the class or of one of its parents, otherwise `False`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant, create_constant_class
from simplibs.constant._writing import rule_declared

class Plain(SimpleConstant):
    _type = int
    _default = 1

rule_declared(Plain)                                                              # -> False
rule_declared(create_constant_class("Even", 2, int, validate=lambda v: v % 2 == 0))   # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
_CACHE: "WeakKeyDictionary[type, bool]" = WeakKeyDictionary()


def rule_declared(owner_class: Any) -> bool:
    try:
        return _CACHE[owner_class]
    except KeyError:
        pass

    declared = False
    for klass in owner_class.__mro__:
        defined = vars(klass)
        if "_validate" in defined:
            declared = not defined.get("__core_class__", False)
            break

    _CACHE[owner_class] = declared
    return declared
```

</details>

💡 The answer for a class never changes, so it is remembered per class; the cache holds the classes weakly.

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

The write raises no card of its own: it raises the cards of the parts it uses.

| Error name                            | Class                | Wraps       | Raised when                                                |
|---------------------------------------|----------------------|-------------|------------------------------------------------------------|
| `CONSTANT_VALUE_NOT_OF_TYPE_ERROR`    | `SimpleRuntimeError` | `TypeError` | An asked value, or a value a composite calculates, has the wrong type. |
| `CONSTANT_VALIDATE_REJECTED_VALUE_ERROR` | `SimpleRuntimeError` | `ValueError` | The rule rejects an asked value, or one a composite calculates. |
| `CONSTANT_VALUE_NOT_HASHABLE_ERROR`   | `SimpleRuntimeError` | `TypeError` | A value to store cannot be hashed.                         |
| `CONSTANT_VALUE_LOCKED_ERROR`         | `SimpleRuntimeError` | `AttributeError` | A change of a locked node, or a write asked for on one.  |

[⬅️ Back to main README](../README.md#-_writing--the-write-of-a-value)
