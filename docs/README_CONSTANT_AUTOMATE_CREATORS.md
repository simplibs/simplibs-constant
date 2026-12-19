# 🏭 `constant/automate_creators` — Constant Classes from a Call

**`create_constant_class` writes the `class` statement for you: a name, a default and, if needed, a type and
a rule — and the result is checked exactly like a class you wrote by hand.**

`automate_creators/` holds one public function, `create_constant_class`, and its two private folders:
`_helpers/` (turning a callable into a rule) and `_validations/` (the checks of its own arguments and the card for a rule that cannot be used). The
class it returns derives directly from `SimpleConstant`, so every check of
[`_type`, `_default`](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md) and
[`_validate`](metadata/README_CONSTANT_CLASSMETHOD.md) applies to it as well.

```python
from simplibs.constant import create_constant_class
```

| You pass …                                  | The class gets …                              |
|---------------------------------------------|-----------------------------------------------|
| `default`                                   | `_default`, and `_type = type(default)`       |
| `value_type`                                | `_type`, instead of the type of the default   |
| `validate` as a callable of one value (`lambda value: …`, a function, a `partial`, an object with `__call__`) | `_validate`, wrapped to the full signature |
| `validate` as a function `(cls, value, *, return_bool=False)` | `_validate`, as it is            |

---

## A note on the type taken from the default

Without `value_type` the type is `type(default)`, exactly: `create_constant_class("Ratio", 0)` is an `int`
constant, and `0.5` will be refused. Pass `value_type=int | float` when the default does not say enough.

## A note on the rule

Two forms are accepted. The **short form** is any callable that takes one value (`lambda value: value > 0`,
a plain `def rule(value)`, a `functools.partial`, an object with `__call__`): it is wrapped in a function with
the full signature, and the wrapper calls it. The **full form** is a function with the signature of
[`_validate`](README_CONSTANT_SIMPLE_CONSTANT.md#_validate), `(cls, value, *, return_bool)`, which is used as
it is. Anything else (a function with other parameters, a number, `None`, a built-in without a signature)
is refused with `CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`. Either way, the rule must accept the default.

## A note on the class that comes out

The created class declares `__slots__ = ()`, so its instances have no `__dict__`, and its `__module__` is the
module of the **caller** (not of this library; see [`caller_module`](#caller_module)), so a class made in your
module reads as yours in a traceback and in `repr`.

---

## 🧭 Table of Contents

* [`create_constant_class`](#create_constant_class)
* [`process_validate`](#process_validate)
* [`validate_class_name_is_str`](#validate_class_name_is_str)
* [`validate_constant_has_default`](#validate_constant_has_default)
* [`raise_creator_validate_not_valid`](#raise_creator_validate_not_valid)
* [`caller_module`](#caller_module)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-automate_creators--constant-classes-from-a-call)

---

### `create_constant_class`

Creates a subclass of `SimpleConstant` from a call.

**Parameters:**
* `class_name` (*str*): The name of the new class; a non-empty string.
* `default` (*Any*): The default value; neither `None` nor `UNSET`.
* `value_type` (*type | UnionType*, default `UNSET`): The type; `UNSET` takes `type(default)`.
* `validate` (*Callable*, default `UNSET`): The rule: a callable of one value, or a function with the full signature.
* `module` (*str | None*, default `None`): The `__module__` of the new class; `None` takes the module of the caller ([`caller_module`](#caller_module)).

**Returns:**
* The new constant class.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR`, also a `TypeError`): `class_name`
  is not a non-empty string.
* `SimpleDefinitionError` (`CONSTANT_CREATOR_DEFAULT_MISSING_ERROR`, also a `ValueError`): `default` is
  `None` or `UNSET`.
* `SimpleDefinitionError` (`CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`, also a `TypeError`): `validate`
  cannot be used as a rule.
* Every `SimpleDefinitionError` of writing a constant class by hand (a wrong type, a default of another
  type, a rule that rejects the default …).

**Example usage:**
```python
from simplibs.constant import create_constant_class

Percent = create_constant_class("Percent", 50, validate=lambda value: 0 <= value <= 100)
Percent().value                    # -> 50
Percent.is_valid(101)              # -> False
Percent.meta.value_type_name       # -> 'int'

Ratio = create_constant_class("Ratio", 0.5, value_type=int | float)
Ratio.is_valid(1)                  # -> True

create_constant_class("Empty", None)                               # -> raises: CONSTANT_CREATOR_DEFAULT_MISSING_ERROR — a constant needs a default
create_constant_class("Positive", 0, validate=lambda value: value > 0)   # -> raises: CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR — 0 is not positive
```

<details>
<summary>🔍 Under the hood</summary>

```python
def create_constant_class(
    class_name: str,
    default: Any,
    value_type: type | UnsetType = UNSET,
    validate: Callable | UnsetType = UNSET,
    module: str | None = None,
) -> "SimpleClassLike":
    """Dynamically creates a SimpleConstant leaf subclass.

    Args:
        class_name: Target name of the generated class.
        default: Mandatory initial default value for the constant.
        value_type: Explicit value type override; if UNSET, inferred from default type.
        validate: Optional rule: a callable with one positional argument, or a function `(cls, value, *, return_bool)`.
        module: `__module__` of the new class; the module of the caller if not given.

    Returns:
        Newly created SimpleConstant subclass blueprint.

    Raises:
        SimpleDefinitionError: If class_name is invalid, the default is UNSET or None, or `validate` cannot be used.
    """

    # 1. Parameter boundary validations
    if not (
        isinstance(class_name, str)
        and class_name.strip()
        and default is not None
        and default is not UNSET
    ):
        validate_class_name_is_str(class_name)
        validate_constant_has_default(class_name, default)

    # 2. Infer value type if omitted
    if value_type is UNSET:
        value_type = type(default)

    # 3. Prepare class namespace blueprint
    namespace = {
        "__module__": module or caller_module(),
        "__slots__": (),
        "_default": default,
        "_type": value_type,
    }

    # 4. Attach normalized validation handler if provided
    if validate is not UNSET:
        # noinspection PyTypeChecker
        _validate = process_validate(validate, class_name)
        namespace["_validate"] = classmethod(_validate)

    # 5. Dynamically instantiate subclass and return
    new_class = type(class_name, (SimpleConstant,), namespace)
    new_class: "SimpleClassLike"
    return new_class
```

</details>

**The cheap path first.** The two checks of the arguments run only when the joint test (a non-empty name and
a default) fails, so a correct call builds no card.

💡 The name is not checked to be an identifier: `"my constant"` makes a class of that name. A card about the rule
shows the code of **your** function (the wrapper is looked through), and for a lambda its source line.

[▲ Back to top](#-table-of-contents)

---

### `process_validate`

Gives a rule the signature of `_validate`: the full form is returned as it is, a callable of one value is wrapped,
anything else ends in a card. The signature of a plain function is read from its code object; any other
callable is asked for its signature. Part of the [shared API](README_CONSTANT_SHARED_API.md), so a creator of a
layer above treats its rules the same way.

**Parameters:**
* `validate` (*Any*): The rule as the user passed it.
* `class_name` (*str*): The name of the class that is being created, for the card.

**Returns:**
* A function `(cls, value, *, return_bool=False)`: the rule itself in the full form, a wrapper otherwise.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`): The rule cannot be used.

**Example usage:**
```python
from simplibs.constant.shared_api import process_validate

rule = process_validate(lambda value: value > 0, "Positive")
rule(None, 5)                      # -> True
rule(None, -5, return_bool=True)   # -> False
process_validate(5, "Positive")    # -> raises: CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR — a number is not a rule
```

<details>
<summary>🔍 Under the hood</summary>

```python
def process_validate(
    validate: Any,
    class_name: str,
) -> Callable:
    """Turn the `validate` argument of the creator into a function `(cls, value, *, return_bool)`.

    Two forms are accepted: the full form, which is returned as it is, and any callable with one
    positional argument, which is wrapped.

    Args:
        validate: The rule as the user passed it.
        class_name: The name of the class that is being created, for the card.

    Returns:
        A function with the signature `(cls, value, *, return_bool=False)`.
    """

    # 1. A plain function: its signature is read from the code object, without `inspect`
    if type(validate) is FunctionType:
        code = validate.__code__

        # 1.1 The full form: nothing to do
        if (
            code.co_argcount == 2
            and code.co_kwonlyargcount == 1
            and code.co_varnames[:3] == ("cls", "value", "return_bool")
        ):
            return validate

        # 1.2 One positional argument: wrap it
        if code.co_argcount == 1 and code.co_kwonlyargcount == 0:
            return _wrap(validate)

        # 1.3 Anything else
        raise_creator_validate_not_valid(validate, class_name)

    # 2. Another callable (`partial`, a built-in, an object with `__call__`): ask for its signature
    if callable(validate):
        try:
            inspect.signature(validate).bind(None)
        except (TypeError, ValueError):
            raise_creator_validate_not_valid(validate, class_name)
        return _wrap(validate)

    # 3. Not callable
    raise_creator_validate_not_valid(validate, class_name)
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `validate_class_name_is_str`

The check of `class_name`: a quiet exit for a non-empty string, a card for anything else. Part of the
[shared API](README_CONSTANT_SHARED_API.md).

**Parameters:**
* `class_name` (*Any*): The value passed as the class name.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR`, also a `TypeError`).

**Example usage:**
```python
from simplibs.constant import create_constant_class

create_constant_class("   ", 1)    # -> raises: CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR — the name is blank
create_constant_class(5, 1)        # -> raises: CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR — the name is not a str
```

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_class_name_is_str(class_name: Any) -> None | NoReturn:
    """Check that `class_name` is a non-empty string.

    Args:
        class_name: The value passed as the class name.
    """

    # 1. Quiet exit for a valid name
    if isinstance(class_name, str) and class_name.strip():
        return

    # 2. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR",
        label="class_name",
        expected="A non-empty string for the class name.",
        value=class_name,
        problem=(
            "Provided class name must be a non-empty string.",
            f"Received type '{type(class_name).__name__}'.",
        ),
        context="Attempted to dynamically generate a class blueprint, but 'class_name' validation failed.",
        how_to_fix=(
            "Pass a valid string for 'class_name', e.g. class_name='MyCustomConstant'.",
            "Ensure class_name is not empty or whitespace-only.",
        ),
        exception=TypeError,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `validate_constant_has_default`

The check of `default`: a quiet exit for a value, a card for `None` or `UNSET`. Part of the
[shared API](README_CONSTANT_SHARED_API.md).

**Parameters:**
* `class_name` (*str*): The name of the class being created, for the card.
* `default` (*Any*): The default that was passed.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_CREATOR_DEFAULT_MISSING_ERROR`, also a `ValueError`).

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_constant_has_default(
    class_name: str,
    default: Any,
) -> None | NoReturn:
    """Check that the default is neither `UNSET` nor `None`.

    Args:
        class_name: Name of the class being created.
        default: The default value that was passed.
    """

    # 1. Only a missing default reaches the card
    if default is UNSET or default is None:
        # 1.1 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_CREATOR_DEFAULT_MISSING_ERROR",
            label="default",
            expected="A default value that is neither UNSET nor None.",
            value=default,
            problem=(
                f"Attempted to create constant class '{class_name}' with an invalid default value ({default!r}).",
                "Constant default values cannot be UNSET or None."
            ),
            context=(
                f"Dynamic creator requires a concrete non-None default value for constant '{class_name}' "
                f"to infer the type of the value from it."
            ),
            how_to_fix=(
                "Provide a concrete initial value for 'default' (e.g. 0, '', False, or a specific domain object).",
                "Do not use None as a default value: a constant never holds None.",
                "Supported optional parameters for constants: 'value_type', 'validate'.",
            ),
            exception=ValueError,
        )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `raise_creator_validate_not_valid`

Raises the card for a `validate` that cannot be used as a rule. `process_validate` calls it; a layer that brings its
own creator can call it too (part of the [shared API](README_CONSTANT_SHARED_API.md)).

**Parameters:**
* `validate` (*Any*): The value that was passed as the rule.
* `class_name` (*str*): The name of the class that is being created, for the card.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`, also a `TypeError`): always.

**Example usage:**
```python
from simplibs.constant import create_constant_class

create_constant_class("Positive", 1, validate=lambda a, b: True)   # -> raises: CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR — two arguments, no `cls`/`return_bool`
```

<details>
<summary>🔍 Under the hood</summary>

```python
def raise_creator_validate_not_valid(
    validate: Any,
    class_name: str,
) -> NoReturn:
    """Raise the error for a `validate` argument that the creator cannot use as a rule.

    Args:
        validate: What was passed as `validate`.
        class_name: The name of the class that is being created.
    """

    # 1. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR",
        label="validate",
        value=validate,
        expected="A function with one positional argument, or a function '(cls, value, *, return_bool)'.",
        problem=f"The 'validate' argument of the constant '{class_name}' cannot be used as a rule.",
        context=f"Dynamic creator for the constant class '{class_name}'.",
        how_to_fix=(
            "Pass a callable that takes the value and returns True (or None) to accept it, False to reject it.",
            "Short form: any callable with one positional argument, e.g. 'lambda value: value > 0'.",
            "Full form: a function '(cls, value, *, return_bool)', as '_validate' of a class.",
            "A function with other parameters, a number or None cannot be used.",
        ),
        exception=TypeError,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `caller_module`

Finds the module that called a creator: it walks up the stack and returns the first module that is not part of
the library (`simplibs.constant`, `simplibs.object`). The package is compared by its **whole** name, so a
module of yours called `simplibs.objectives` is not taken for the library. When every frame belongs to the
library, the answer is `"__main__"`. Part of the [shared API](README_CONSTANT_SHARED_API.md), so a creator of a
layer above names the module of its caller the same way.

**Returns:**
* The name of the module (*str*).

**Raises:**
* Nothing.

**Example usage:**
```python
from simplibs.constant import create_constant_class

Price = create_constant_class("Price", 1, int)
Price.__module__                   # -> the module you called create_constant_class from, e.g. 'myapp.prices'
```

<details>
<summary>🔍 Under the hood</summary>

```python
# Frames of these packages belong to the library, not to the caller
_LIBRARY_PREFIXES = ("simplibs.constant", "simplibs.object")


def caller_module() -> str:
    """The name of the first module up the stack that is not a creator of the library."""
    frame = sys._getframe(1)
    while frame is not None:
        name = frame.f_globals.get("__name__", "__main__")
        if not any(name == p or name.startswith(f"{p}.") for p in _LIBRARY_PREFIXES):
            return name
        frame = frame.f_back
    return "__main__"
```

</details>

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                                  | Class                   | Wraps        | Raised by                        | When                                          |
|---------------------------------------------|-------------------------|--------------|----------------------------------|-----------------------------------------------|
| `CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR` | `SimpleDefinitionError` | `TypeError`  | `validate_class_name_is_str`     | `class_name` is not a non-empty string.       |
| `CONSTANT_CREATOR_DEFAULT_MISSING_ERROR`    | `SimpleDefinitionError` | `ValueError` | `validate_constant_has_default`  | `default` is `None` or `UNSET`.               |
| `CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR` | `SimpleDefinitionError` | `TypeError`  | `process_validate` (`raise_creator_validate_not_valid`) | `validate` is not a callable of one value, nor the full form. |

[⬅️ Back to main README](../README.md#-automate_creators--constant-classes-from-a-call)
