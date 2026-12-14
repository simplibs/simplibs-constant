# 🪞 `constant/protocols` — Shapes for Annotations

**Names for "something shaped like a constant class, its metadata or its instance" — so a function can
describe its parameter without importing the class.**

`protocols/` holds the types that the functions of `constant` (and of the libraries built on it) write in
their signatures. Each name describes a *shape*: the attributes and methods a value must have. None of
them does any work, and none of them raises anything. Two protocols of
[`simplibs-base`](https://pypi.org/project/simplibs-base/) are re-exported here, so one import serves both
layers.

```python
from simplibs.constant.protocols import SimpleClassLike, SimpleMetadataLike, SimpleInstanceLike
from simplibs.constant.protocols import PathTuple, ValidTypes
```

*(The root of `protocols` exports fourteen names and the module `alias_typings`. Unlike in `base`, the two
type aliases are exported from the root as well.)*

---

## A note on `Like` and `Type`

As in `base`, `SimpleClassLike` names the protocol of **this layer** (`SimpleConstantProtocol`) and
`SimpleClassType` the protocol of **the layer below** (`SimpleBaseProtocol` of `base`). A layer built on
`constant` points its own `Like` at its own protocol and its `Type` at the one here. The instance pair does
not follow the rule today: `SimpleInstanceLike` and `SimpleInstanceType` are both
`SimpleConstantInstanceProtocol`.

## A note on what the runtime check proves

The protocols of the class and of the metadata (`SimpleConstantProtocol`, `SimpleConstantMetadataProtocol`,
`ClassMethodProtocol` and the `Like` / `Type` names of them) are `@runtime_checkable`, so `isinstance` works.
It checks that the **names exist**, not that their values have the right types. A constant class passes for
`SimpleConstantProtocol`, and its `meta` for `SimpleConstantMetadataProtocol`.

## A note on the instance protocols

`AtomInstanceProtocol`, `SimpleConstantInstanceProtocol` and the names `SimpleInstanceLike` and
`SimpleInstanceType` are **for the type checker only**: `isinstance` against them raises `TypeError`.

The reason: `AtomInstanceProtocol` derives from `SimpleConstantProtocol`, the shape of a **class**, which
(through `SimpleBaseProtocol`) asks for a `__call__`. An instance of a constant is not callable, so a
runtime check could never pass for a real instance. They carry no `@runtime_checkable` and, because
that flag is inherited from the parents, set `_is_runtime_protocol = False`, so the check is refused
instead of quietly answering `False`.

One protocol describes both variants of an atom, so it lists `_root_value_setter`, which only the **mutable**
variant has: an immutable instance takes no write and has no such method. Code that calls it checks
`_is_mutable` first.

---

## 🧭 Table of Contents

* [`classes/` — the shape of a constant class](#classes--the-shape-of-a-constant-class)
* [`metadata/` — the shape of its metadata](#metadata--the-shape-of-its-metadata)
* [`instance/` — the shape of an atom and of an instance](#instance--the-shape-of-an-atom-and-of-an-instance)
* [`methods/` — the shape of a bound classmethod](#methods--the-shape-of-a-bound-classmethod)
* [`alias_typings/` — short names for types](#alias_typings--short-names-for-types)
* [Quick reference — all 14 names](#quick-reference--all-14-names)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-protocols--shapes-for-annotations)

---

## `classes/` — the shape of a constant class

| Name                     | Kind                | Description                                                                                       |
|--------------------------|---------------------|---------------------------------------------------------------------------------------------------|
| `SimpleConstantProtocol` | Protocol            | A constant class: `_type`, `_default`, the rule `_validate` and the five public classmethods, on top of `SimpleBaseProtocol`. |
| `SimpleClassLike`        | Alias of a protocol | `SimpleConstantProtocol`; the annotation of a constant-class parameter.                           |
| `SimpleClassType`        | Alias of a protocol | `SimpleBaseProtocol` of `base`; the same idea one layer down.                                     |

[▲ Back to top](#-table-of-contents)

---

## `metadata/` — the shape of its metadata

| Name                             | Kind                | Description                                                                                       |
|----------------------------------|---------------------|---------------------------------------------------------------------------------------------------|
| `SimpleConstantMetadataProtocol` | Protocol            | The metadata of a constant class: `value_type`, `default`, `validate`, `value_type_name`, `is_constant` and the two atom classes, on top of `SimpleBaseMetadataProtocol`. |
| `SimpleMetadataLike`             | Alias of a protocol | `SimpleConstantMetadataProtocol`; the annotation of a metadata parameter.                         |

[▲ Back to top](#-table-of-contents)

---

## `instance/` — the shape of an atom and of an instance

| Name                             | Kind                | Description                                                                                       |
|----------------------------------|---------------------|---------------------------------------------------------------------------------------------------|
| `AtomInstanceProtocol`           | Protocol            | An atom: the slots `_value`, `_owner`, `_locked`, the property `value` (with a setter), `owner` and `_root_value_setter(value, recalculate_up=True) -> bool` (mutable variant only). For typing only. |
| `SimpleConstantInstanceProtocol` | Protocol            | An instance made by calling a constant class: an atom with the markers of `SimpleInstanceBaseProtocol`. |
| `SimpleInstanceLike`             | Alias of a protocol | `SimpleConstantInstanceProtocol`; the annotation of an instance parameter.                        |
| `SimpleInstanceType`             | Alias of a protocol | `SimpleConstantInstanceProtocol` as well (see [the note](#a-note-on-like-and-type)).              |
| `InstanceBaseProtocol`           | Re-exported         | From `simplibs.base.protocols`: an instance with markers, `init_mixins()` and `meta`.             |
| `SimpleInstanceBaseProtocol`     | Re-exported         | From `simplibs.base.protocols`: the markers of a generated class.                                 |

[▲ Back to top](#-table-of-contents)

---

## `methods/` — the shape of a bound classmethod

| Name                  | Kind     | Description                                                                                         |
|-----------------------|----------|-----------------------------------------------------------------------------------------------------|
| `ClassMethodProtocol` | Protocol | A method bound to its class: `__func__`, `__self__` and a call. The method checks of [`process_classmethod`](metadata/README_CONSTANT_CLASSMETHOD.md#process_classmethod) are written against it. |

The module also holds `FunctionProtocol` (the attributes of a function that the checks read:
`__annotations__`, `__defaults__`, `__kwdefaults__`, `__code__` …). It is not exported from the root of
`protocols`; it is the type of `ClassMethodProtocol.__func__`.

[▲ Back to top](#-table-of-contents)

---

## `alias_typings/` — short names for types

| Name         | Definition           | Description                                                                 |
|--------------|----------------------|-----------------------------------------------------------------------------|
| `ValidTypes` | `type \| UnionType`  | What `_type` becomes after it is processed: a type or a union of types.     |
| `PathTuple`  | `tuple[str, ...]`    | A path to an inner instance: attribute names, from the outside in.          |

They are `TypeAlias` names, not classes, so they exist for the type checker only. `PathTuple` is not used by
a constant itself; it is the type of the `path` parameter of the
[property builders](README_CONSTANT_PROPERTY_BUILDERS.md), which a layer above uses for inner nodes.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 14 names

| Group            | Protocols | Aliases of a protocol | Re-exported | Type aliases | Names                                                                                                   |
|------------------|-----------|-----------------------|-------------|--------------|---------------------------------------------------------------------------------------------------------|
| `classes/`       | 1         | 2                     | 0           | 0            | `SimpleConstantProtocol`, `SimpleClassLike`, `SimpleClassType`                                           |
| `metadata/`      | 1         | 1                     | 0           | 0            | `SimpleConstantMetadataProtocol`, `SimpleMetadataLike`                                                  |
| `instance/`      | 2         | 2                     | 2           | 0            | `AtomInstanceProtocol`, `SimpleConstantInstanceProtocol`, `SimpleInstanceLike`, `SimpleInstanceType`, `InstanceBaseProtocol`, `SimpleInstanceBaseProtocol` |
| `methods/`       | 1         | 0                     | 0           | 0            | `ClassMethodProtocol`                                                                                   |
| `alias_typings/` | 0         | 0                     | 0           | 2            | `ValidTypes`, `PathTuple`                                                                               |
| **Total**        | **5**     | **5**                 | **2**       | **2**        | **14**                                                                                                  |

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.protocols import SimpleConstantProtocol, SimpleConstantMetadataProtocol, AtomInstanceProtocol

class Age(SimpleConstant):
    _type = int
    _default = 0

isinstance(Age, SimpleConstantProtocol)                  # -> True
isinstance(Age.meta, SimpleConstantMetadataProtocol)     # -> True
isinstance(int, SimpleConstantProtocol)                  # -> False
isinstance(Age(), AtomInstanceProtocol)                  # -> raises: TypeError — for annotations only
```

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

It raises no cards of its own. Python itself raises `TypeError` for `isinstance` against an instance
protocol (see the note above).

[⬅️ Back to main README](../README.md#-protocols--shapes-for-annotations)
