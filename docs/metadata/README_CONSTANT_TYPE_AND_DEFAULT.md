# 🎯 `constant/metadata/init_processors` — The Type and the Default

**`_type` and `_default` are read and checked once, when a constant class is written; a class with a
wrong declaration does not come into existence.**

Two folders of `metadata/init_processors/` hold the first two steps of
[`SimpleConstantMetadata`](../README_CONSTANT_SIMPLE_CONSTANT_METADATA.md): `type/` turns `_type` into a
type or a union and its name, and `default/` checks `_default` against it. Both raise a
`SimpleDefinitionError` the moment the `class` statement runs, and every card of `_type` ends with an
example of the accepted definitions. The third step, the rule `_validate`, has its
[own page](README_CONSTANT_CLASSMETHOD.md).

```python
from simplibs.constant.shared_api import process_type, exception_info_for_default
```

*(`process_type` and `exception_info_for_default` are part of the [shared API](../README_CONSTANT_SHARED_API.md);
`process_default_for_constant` is imported from its folder,
`simplibs.constant.metadata.init_processors.default`.)*

| `_type` is …                         | Result                                     |
|--------------------------------------|--------------------------------------------|
| a class (`int`)                      | `int`, named `'int'`                       |
| a union (`int \| str`)               | the union, named `'int \| str'`            |
| a flat tuple (`(int, str)`)          | the union `int \| str`, named `'int \| str'` |
| a tuple of one type (`(int,)`)       | `int`, named `'int'`                       |
| a `typing.Union[int, str]`           | the union `int \| str`, named `'int \| str'` (`Optional[int]` has `None` in it: a card) |
| missing, `None`, empty, nested, with `None`, `Any`, `list[int]`, a text | a card |

---

## A note on what a type may be

`_type` is used with `isinstance`, so it has to be something `isinstance` accepts and that says one thing:
a class, a union of classes (written with `|`, or with `typing.Union`), or a flat tuple of classes.

* `typing.Union[int, str]` is turned into `int | str`, so it works the same on every Python (since 3.14 they
  are the same object anyway). `Optional[int]` is `int | None`, so it is refused like any union with `None`.
* **Every type is tried with `isinstance` once**, when the class is written. What `isinstance` cannot use ends in
  a card with the replacement: a generic alias (`list[int]` → `list`), `typing.Any` (→ `object`), a `Protocol`
  that is not `@runtime_checkable` (decorate it, or use a class), a `TypedDict`. The cost is one `isinstance`
  per type.
* Every member of a union and every item of a tuple has to be a class, for the same reason.

## A note on `None`

A constant always holds a value, so `NoneType` cannot be one of its types and `None` cannot be its default.
Each place where `None` could slip in has its own card: `_type = None`, a union with `None`, a tuple with
`None`, and `_default = None`.

## A note on the order of the checks

The cheap test runs first and the cards are built only when it failed: for `_type` the test is "missing,
`None` or empty", for `_default` "missing, `None` or of another type". A declaration that passes builds no
card at all.

---

## 🧭 Table of Contents

* [`process_type`](#process_type)
* [`process_default_for_constant`](#process_default_for_constant)
* [`exception_info_for_default`](#exception_info_for_default)
* [Quick reference — all 3 functions](#quick-reference--all-3-functions)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-metadatainit_processorstype-and-default--the-type-and-the-default)

---

### `process_type`

Reads and checks the `_type` of a constant class, and returns the type with its name.

**Parameters:**
* `owner_class` (*SimpleClassLike*): The constant class that is being written.

**Returns:**
* `tuple[type | UnionType, str]`: The type (a class or a union) and its name as text, for messages.

**Raises:**

| Check, in order                                  | Error name                                 | Wraps            |
|--------------------------------------------------|--------------------------------------------|------------------|
| `_type` is not defined                           | `CONSTANT_TYPE_NOT_DEFINED_ERROR`          | `AttributeError` |
| `_type` is `None` or `NoneType`                  | `CONSTANT_TYPE_IS_NONE_ERROR`              | `TypeError`      |
| `_type` is empty (`()`)                          | `CONSTANT_TYPE_IS_EMPTY_ERROR`             | `ValueError`     |
| a union contains `NoneType`                      | `CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR`  | `TypeError`      |
| a tuple contains a tuple                         | `CONSTANT_TYPE_TUPLE_NESTED_ERROR`         | `TypeError`      |
| a tuple contains `None` or `NoneType`            | `CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR`  | `TypeError`      |
| anything else that is not a class (a member of a union, an item of a tuple, `_type` itself) | `CONSTANT_TYPE_NOT_VALID_ERROR` | `TypeError` |

All are `SimpleDefinitionError`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Code(SimpleConstant):
    _type = (int, str)
    _default = 0

Code.meta.value_type_name          # -> 'int | str'
Code.meta.value_type == int | str  # -> True

class Broken(SimpleConstant):
    _type = int | None
    _default = 0                   # -> raises: CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR — a constant always holds a value
```

<details>
<summary>🔍 Under the hood</summary>

```python
def process_type(
    owner_class: "SimpleClassLike",
) -> tuple[type | UnionType, str]:
    """Read and check the `_type` of a constant class.

    Args:
        owner_class: The constant class.

    Returns:
        The type (a type or a `UnionType`) and its name as text.
    """

    # 1. What the class declares
    raw_type = getattr(owner_class, "_type", UNSET)

    # 2. Missing, `None`, `NoneType` or empty: the card
    if raw_type is UNSET or not raw_type or raw_type is NoneType:
        validate_type_is_defined(raw_type, owner_class)
        validate_type_is_not_none(raw_type, owner_class)
        validate_type_is_not_empty(raw_type, owner_class)

    # 3. `typing.Union[...]` (and `Optional[...]`) becomes the union `a | b` on every Python.
    # Python 3.14 makes `typing.Union[...]` the union itself, so only 3.11 to 3.13 have anything to turn here
    # (the pyproject leaves this `if` out of the coverage for that reason).
    if sys.version_info < (3, 14) and not isinstance(raw_type, UnionType) and get_origin(raw_type) is Union:
        try:
            raw_type = reduce(or_, get_args(raw_type))
        except TypeError:
            raise_validate_type_is_not_valid(raw_type, owner_class)

    # 4. A single type
    if isinstance(raw_type, type):
        _check_isinstance(raw_type, owner_class)
        return raw_type, format_type_name(raw_type)

    # 5. A union: no `NoneType` in it, and only classes that `isinstance` accepts
    if isinstance(raw_type, UnionType):
        # 5.1 `NoneType` among the members
        if NoneType in raw_type.__args__:
            raise_union_type_contain_none(owner_class)

        # 5.2 A member that is not a class (`list[int]`), which `isinstance` would refuse
        if not all(isinstance(member, type) for member in raw_type.__args__):
            raise_validate_type_is_not_valid(raw_type, owner_class)

        # 5.3 Every member must work with `isinstance` (`Any`, a non-runtime `Protocol`, a `TypedDict`)
        for member in raw_type.__args__:
            _check_isinstance(member, owner_class)

        # 5.4 The union
        return raw_type, format_type_name(raw_type)

    # 6. A flat tuple of types, turned into a union
    if isinstance(raw_type, tuple):
        valid_types = []
        for inner_type in raw_type:
            # 6.1 A nested tuple, `None` or `NoneType`: the card
            if isinstance(inner_type, tuple) or inner_type is None or inner_type is NoneType:
                validate_type_tuple_is_not_nested(inner_type, raw_type, owner_class)
                validate_type_from_tuple_is_not_none(inner_type, raw_type, owner_class)

            # 6.2 Anything else that is not a class: the card
            elif not isinstance(inner_type, type):
                raise_validate_type_is_not_valid(inner_type, owner_class)

            # 6.3 A class that `isinstance` refuses
            else:
                _check_isinstance(inner_type, owner_class)

            valid_types.append(inner_type)

        # 6.4 One type stays a type, several become a union
        final_type = reduce(or_, valid_types)
        return final_type, format_type_name(final_type)

    # 7. Anything else
    raise_validate_type_is_not_valid(raw_type, owner_class)
```

</details>

**The example in the card.** Every card of `_type` ends with the lines of a valid class: the name of the
class and the nearest core parent (`SimpleConstant`, or the core class of a layer above), with the three
accepted forms. They come from the private helper `_exception_info_for_type`.

[▲ Back to top](#-table-of-contents)

---

### `process_default_for_constant`

Reads and checks the `_default` of a constant class against the type from `process_type`.

**Parameters:**
* `default_type` (*type | UnionType*): The type from `process_type`.
* `owner_class` (*SimpleClassLike*): The constant class that is being written.

**Returns:**
* `Any`: The default value.

**Raises:**

| Check, in order                                  | Error name                                 | Wraps        |
|--------------------------------------------------|--------------------------------------------|--------------|
| `_default` is not defined                        | `CONSTANT_DEFAULT_NOT_DEFINED_ERROR`       | `ValueError` |
| `_default` is `None`                             | `CONSTANT_DEFAULT_IS_NONE_ERROR`           | `ValueError` |
| `_default` is not an instance of the type        | `CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR`     | `TypeError`  |

All are `SimpleDefinitionError`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Name(SimpleConstant):
    _type = str
    _default = ""

Name.meta.default                  # -> ''

class Count(SimpleConstant):
    _type = int
    _default = "0"                 # -> raises: CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR — the default is not an int
```

<details>
<summary>🔍 Under the hood</summary>

```python
def process_default_for_constant(
    default_type: type | UnionType,
    owner_class: "SimpleClassLike",
) -> Any:
    """Read and check the `_default` of a constant class.

    Args:
        default_type: The type from `process_type`.
        owner_class: The constant class.

    Returns:
        The default value.
    """

    # 1. What the class declares
    raw_default = getattr(owner_class, "_default", UNSET)

    # 2. Only a missing, `None` or mismatching default is checked, with the cards
    if (
        raw_default is UNSET
        or raw_default is None
        or not isinstance(raw_default, default_type)
    ):
        validate_default_is_defined(raw_default, owner_class)
        validate_default_is_not_none(raw_default, owner_class)
        validate_default_matches_annotation(raw_default, default_type, owner_class)

    # 3. The default
    return raw_default
```

</details>

💡 An empty value is a value: `""`, `0`, `False` and `[]` are valid defaults. Only `None` and a missing
`_default` are refused.

[▲ Back to top](#-table-of-contents)

---

### `exception_info_for_default`

Collects what the cards of `_default` share: the class name and the context line. Part of the
[shared API](../README_CONSTANT_SHARED_API.md), so a layer above writes the cards of its own default in the
same form.

**Parameters:**
* `owner_class` (*SimpleClassLike*): The class that is being written.

**Returns:**
* `tuple[str, str]`: `(class_name, context)`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.shared_api import exception_info_for_default

class Age(SimpleConstant):
    _type = int
    _default = 0

exception_info_for_default(Age)    # -> ('Age', 'Metadata validation for: Age._default')
```

<details>
<summary>🔍 Under the hood</summary>

```python
def exception_info_for_default(
    owner_class: "SimpleClassLike",
) -> tuple[str, str]:
    """Collect what the `_default` errors share: the class name and the context.

    Args:
        owner_class: The constant class.

    Returns:
        `(class_name, context)`.
    """

    # 1. The names for the message
    attribute_name = "_default"
    class_name = owner_class.__name__

    # 2. The context line
    context = f"Metadata validation for: {class_name}.{attribute_name}"
    return (
        class_name,
        context,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 3 functions

| Function                       | Role                                             | Raises                  |
|--------------------------------|--------------------------------------------------|-------------------------|
| `process_type`                 | `_type` → the type and its name                  | `SimpleDefinitionError` |
| `process_default_for_constant` | `_default`, checked against the type             | `SimpleDefinitionError` |
| `exception_info_for_default`   | the shared facts of the `_default` cards         | —                       |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                                | Class                   | Wraps            | Raised by                      | When                                                        |
|-------------------------------------------|-------------------------|------------------|--------------------------------|-------------------------------------------------------------|
| `CONSTANT_TYPE_NOT_DEFINED_ERROR`         | `SimpleDefinitionError` | `AttributeError` | `process_type`                 | The class has no `_type`.                                   |
| `CONSTANT_TYPE_IS_NONE_ERROR`             | `SimpleDefinitionError` | `TypeError`      | `process_type`                 | `_type` is `None` or `NoneType`.                            |
| `CONSTANT_TYPE_IS_EMPTY_ERROR`            | `SimpleDefinitionError` | `ValueError`     | `process_type`                 | `_type` is an empty value.                                  |
| `CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR` | `SimpleDefinitionError` | `TypeError`      | `process_type`                 | A union in `_type` contains `NoneType`.                     |
| `CONSTANT_TYPE_TUPLE_NESTED_ERROR`        | `SimpleDefinitionError` | `TypeError`      | `process_type`                 | A tuple in `_type` contains a tuple.                        |
| `CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR` | `SimpleDefinitionError` | `TypeError`      | `process_type`                 | A tuple in `_type` contains `None` or `NoneType`.           |
| `CONSTANT_TYPE_NOT_VALID_ERROR`           | `SimpleDefinitionError` | `TypeError`      | `process_type`                 | `_type`, or a part of it, is not a class that `isinstance` accepts. |
| `CONSTANT_DEFAULT_NOT_DEFINED_ERROR`      | `SimpleDefinitionError` | `ValueError`     | `process_default_for_constant` | The class has no `_default`.                                |
| `CONSTANT_DEFAULT_IS_NONE_ERROR`          | `SimpleDefinitionError` | `ValueError`     | `process_default_for_constant` | `_default` is `None`.                                       |
| `CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR`    | `SimpleDefinitionError` | `TypeError`      | `process_default_for_constant` | `_default` is not an instance of `_type`.                   |

[⬅️ Back to main README](../../README.md#-metadatainit_processorstype-and-default--the-type-and-the-default)
