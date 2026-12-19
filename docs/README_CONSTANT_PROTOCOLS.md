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

*(The root of `protocols` exports fifteen names and the module `alias_typings`. Unlike in `base`, the two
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

The reason: an instance is shaped by slots and properties, which a runtime check would only see as names, and
the parent protocols are `@runtime_checkable`, a flag that is inherited. They set `_is_runtime_protocol = False`,
so the check is refused instead of quietly answering something that proves little.

The members of a constant **class** that an instance has too (`meta`, `_type`, `_default`, the rule and the
public classmethods) are one protocol, `SimpleConstantMembersProtocol`. `SimpleConstantProtocol` adds the call
of the class to it, and `AtomInstanceProtocol` builds on the members **without** the call: an instance of a
constant is not callable, so a shape that asked for a call could never be met by a real instance.

One protocol describes both variants of an atom, so it lists `_plan_down`, which only the **mutable**
variant has: an immutable instance takes no write and has no such method. Code that calls it checks
`_is_mutable` first.

---

## 🧭 Table of Contents

* [`classes/` — the shape of a constant class](#classes--the-shape-of-a-constant-class)
* [`metadata/` — the shape of its metadata](#metadata--the-shape-of-its-metadata)
* [`instance/` — the shape of an atom and of an instance](#instance--the-shape-of-an-atom-and-of-an-instance)
* [`methods/` — the shape of a bound classmethod](#methods--the-shape-of-a-bound-classmethod)
* [`alias_typings/` — short names for types](#alias_typings--short-names-for-types)
* [Quick reference — all 14 names](#quick-reference--all-15-names)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-protocols--shapes-for-annotations)

---

## `classes/` — the shape of a constant class

| Name                     | Kind                | Description                                                                                       |
|--------------------------|---------------------|---------------------------------------------------------------------------------------------------|
| `SimpleConstantProtocol` | Protocol            | A constant class: the members below and the call of the class, on top of `SimpleBaseProtocol`. |
| `SimpleConstantMembersProtocol` | Protocol     | What a constant class and its instance have in common: `meta`, `_type`, `_default`, the rule `_validate` and the five public classmethods, without the call. |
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
| `AtomInstanceProtocol`           | Protocol            | An atom: the slots `_value`, `_owner`, `_locked`, the property `value` (with a setter), `owner` and `_plan_down(value, pairs)` (mutable variant only). Built on `SimpleConstantMembersProtocol`. For typing only. |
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

## Quick reference — all 15 names

| Group            | Protocols | Aliases of a protocol | Re-exported | Type aliases | Names                                                                                                   |
|------------------|-----------|-----------------------|-------------|--------------|---------------------------------------------------------------------------------------------------------|
| `classes/`       | 2         | 2                     | 0           | 0            | `SimpleConstantProtocol`, `SimpleConstantMembersProtocol`, `SimpleClassLike`, `SimpleClassType`          |
| `metadata/`      | 1         | 1                     | 0           | 0            | `SimpleConstantMetadataProtocol`, `SimpleMetadataLike`                                                  |
| `instance/`      | 2         | 2                     | 2           | 0            | `AtomInstanceProtocol`, `SimpleConstantInstanceProtocol`, `SimpleInstanceLike`, `SimpleInstanceType`, `InstanceBaseProtocol`, `SimpleInstanceBaseProtocol` |
| `methods/`       | 1         | 0                     | 0           | 0            | `ClassMethodProtocol`                                                                                   |
| `alias_typings/` | 0         | 0                     | 0           | 2            | `ValidTypes`, `PathTuple`                                                                               |
| **Total**        | **6**     | **5**                 | **2**       | **2**        | **15**                                                                                                  |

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
