# 🏛️ `SimpleConstant` — The Base of Every Constant

**One value of one type, with a default and an optional rule — declared once, checked when the class is
written, and offered as five classmethods.**

A constant class derives from `SimpleConstant` and declares three things: `_type`, `_default` and, if it
needs one, a classmethod `_validate`. The moment the class is written, all three are checked (the type, the
default against the type, the rule against its signature and against the default). The class then offers
five public classmethods, and calling it creates an instance that holds one value.

```python
from simplibs.constant import SimpleConstant
```

Every public method takes the value first. Each check has a boolean mode (`return_bool=True`) that never
raises, and an exception mode (the default) that raises a card.

| You want to … | Use |
|---|---|
| check only the type | `validate_type` |
| check the type and the rule, with a card on failure | `validate` |
| ask yes or no, never raise | `is_valid` |
| get the value that may be stored (`None` → the default if asked) | `normalize` |
| say no from inside your own `_validate`, with a reason | `bool_or_raise_validate_error` |

---

## A note on the declaration points

| Attribute   | What it holds                                              | Checked by |
|-------------|------------------------------------------------------------|------------|
| `_type`     | a type, a union (`int \| str`) or a flat tuple of types    | [`process_type`](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#process_type) |
| `_default`  | the starting value; an instance of `_type`, never `None`   | [`process_default_for_constant`](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#process_default_for_constant) |
| `_validate` | the rule, a classmethod `(cls, value, *, return_bool=False)` | [`process_classmethod`](metadata/README_CONSTANT_CLASSMETHOD.md#process_classmethod) |

A subclass inherits all three and may override any of them. Every class is checked when it is written,
also a subclass that only changes `_default`: its default has to pass the inherited rule.

## A note on `None`

A constant always holds a value, so `None` is never a value of it: `_type` may not contain `NoneType`,
`_default` may not be `None`, and `normalize(None)` raises unless it is asked to use the default instead.
The setter of an instance asks for that, so `instance.value = None` resets the instance to its default.

## A note on `return_bool`

The rule and the checks follow one contract. In the exception mode a refused value raises a card; in the
boolean mode it returns `False` and nothing leaves the call, not even an exception raised inside the rule.
That is how the setter, the tests and user code can ask "is this valid?" without a `try`. An exception that
is not a card of the library (a bug inside the rule) still gives `False`, but it is not lost: it is written
to the logger `simplibs.constant` at `DEBUG`, with its traceback.

## A note on what the rule may return

Only `False` rejects a value. `True` and `None` accept it, so a rule that only raises (or only calls
`bool_or_raise_validate_error`) may end without a `return`. Anything else (a number, a text, `0`, `[]`) is
neither yes nor no, and it is **not** read as one by its truthiness:

* when the rule returns it for the default, the definition of the class ends with
  `CONSTANT_METHOD_RETURN_TYPE_ERROR` (the rule is run once with the default when the class is written);
* when it returns it later, for some other value, `validate` raises `CONSTANT_VALIDATE_INVALID_RETURN_ERROR`
  (a `TypeError`), and in the boolean mode (`return_bool=True`) the answer is `False`.

---

## 🧭 Table of Contents

* [`SimpleConstant`](#simpleconstant)
* [`_validate`](#_validate)
* [`validate_type`](#validate_type)
* [`validate`](#validate)
* [`is_valid`](#is_valid)
* [`normalize`](#normalize)
* [`bool_or_raise_validate_error`](#bool_or_raise_validate_error)
* [Quick reference — all 7 items](#quick-reference--all-7-items)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-the-simpleconstant-class--one-value-one-type-one-rule)

---

### `SimpleConstant`

The core class of the constant layer: derive from it to declare a constant. `SimpleConstant` itself is a
building block (`__core_class__ = True`), so it cannot be called.

**Class attributes:**
* `_type` (*ValidTypes*): The type of the value. `UNSET` on `SimpleConstant`; every constant class defines it.
* `_default` (*Any*): The default value. `UNSET` on `SimpleConstant`; every constant class defines it.
* `__metadata_process__`: `SimpleConstantMetadata`, the [metadata](README_CONSTANT_SIMPLE_CONSTANT_METADATA.md)
  calculated for each constant class.

**Calling a constant class** (through the metaclass of `base`):
* `mixins` (*tuple*, keyword-only, default `()`): The mixins of the instance.
* `as_atom` (*bool*, keyword-only, default `False`): Accepted and ignored; a constant is always an atom. The
  parameter belongs to the call of every layer built on `base`, so a constant takes it and does nothing with it.
* `mutable` (*bool*, keyword-only, default `True`): `False` makes an instance that refuses every write to its
  `value` with `CONSTANT_VALUE_LOCKED_ERROR`.

**Returns:**
* An instance of the generated class `<ClassName>Instance`, holding the default as its `value`.

**Raises:**
* `SimpleDefinitionError`: When the class is written, for a wrong `_type`, `_default` or `_validate` (see
  the [type and default](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md) and the
  [classmethod](metadata/README_CONSTANT_CLASSMETHOD.md) checks).
* `SimpleInitializationError` (`CONSTANT_META_UNHASHABLE_DEFAULT_ERROR`): The first instance of a
  class whose default cannot be hashed (any instance, mutable or not). Plus the errors of `base` for the call (`mixins`, switches).

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

age = Age()
age.value                          # -> 0
age.value = 42
age.value                          # -> 42
isinstance(age, Age)               # -> True
type(age).__name__                 # -> 'AgeInstance'
Age.meta.value_type_name           # -> 'int'
SimpleConstant()                   # -> raises: BASE_INSTANCE_CLASS_NOT_INSTANTIABLE_ERROR — a core class is not called
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleConstant(SimpleBase):
    """Base class of every constant: one value of one type, with a default and an optional rule.

    Declare `_type`, `_default` and, if needed, a classmethod `_validate`. The class then offers
    `validate`, `validate_type`, `is_valid` and `normalize`, and creates instances that hold a value.

    Attributes:
        _type: The type of the value (a type, a union, or a flat tuple of types).
        _default: The default value; it must be an instance of `_type`.
    """

    __metadata_process__ = SimpleConstantMetadata
    __slots__ = ()

    __core_class__ = True
    __instantiable__ = False

    _type: "ValidTypes" = UNSET
    _default: Any = UNSET

    @classmethod
    def _validate(
        cls,
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool | None:
        """The rule of the constant; override it in a subclass. The default accepts every value.

        Return `False` (or call `bool_or_raise_validate_error`) to reject a value; `True` or `None` accept it.
        """
        return True

    @classmethod
    def validate_type(
        cls: "SimpleConstantProtocol",
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Check that the value has the type of the constant.

        Args:
            value: The value to check.
            return_bool: Return `False` instead of raising.

        Returns:
            `True` for a value of the right type, `False` for another type when `return_bool` is set.

        Raises:
            SimpleRuntimeError: The value has another type (also a `TypeError`).
        """
        return _validate_type(cls, value, return_bool=return_bool)

    @classmethod
    def validate(
        cls: "SimpleConstantProtocol",
        value: Any,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Validate a value: its type first, then the rule `_validate`.

        Args:
            value: The value to validate.
            return_bool: Return `False` instead of raising.

        Returns:
            `True` for a valid value, `False` for an invalid one when `return_bool` is set.

        Raises:
            SimpleRuntimeError: The type is wrong, the rule rejects the value (also a `ValueError`),
                or the rule raised an unexpected exception.
        """
        return _validate(cls, value, return_bool=return_bool)

    @classmethod
    def is_valid(
        cls: "SimpleConstantProtocol",
        value: Any,
    ) -> bool:
        """Tell whether a value is valid, without raising.

        Args:
            value: The value to check.

        Returns:
            `True` for a valid value, otherwise `False`.
        """
        return cls.validate(value, return_bool=True)

    @classmethod
    def normalize(
        cls: "SimpleConstantProtocol",
        value: Any,
        *,
        process_none: bool = False,
    ) -> Any:
        """Return the value that may be stored.

        Args:
            value: The value to normalize.
            process_none: Replace `None` with the default instead of raising.

        Returns:
            The default for `None` (if asked), otherwise the validated value.

        Raises:
            SimpleRuntimeError: The value is `None` and `process_none` is not set, or it is invalid.
        """
        return _normalize(cls, value, process_none=process_none)

    @classmethod
    def bool_or_raise_validate_error(
        cls: "SimpleConstantProtocol",
        value: Any,
        problem: str,
        *,
        return_bool: bool = False,
    ) -> bool:
        """Report a rejection from inside `_validate`: return `False`, or raise with the problem.

        Args:
            value: The rejected value.
            problem: What is wrong with the value.
            return_bool: Return `False` instead of raising.

        Returns:
            `False` when `return_bool` is set.

        Raises:
            SimpleRuntimeError: In the exception mode (also a `ValueError`).
        """
        return _bool_or_raise_validate_error(cls, value, problem, return_bool=return_bool)
```

</details>

**An instance is also an instance of its class.** The generated class derives from the atom class, which
derives from `InstanceBase` and from the constant class, so `isinstance(age, Age)` holds and the five
classmethods can be called on the instance as well (`age.is_valid(5)`).

**An instance is a container, not a value.** Two instances are two objects: `Age() == Age()` is `False`, and
the `hash` of an instance is its identity, not its value. This is on purpose: a constant is a holder of one
value, and what makes two holders "equal" is decided by the layer above that puts them together. Compare
`.value` when you mean the value. The default has to be hashable because **the value** is hashed when it is
stored (so that a mutable object is never shared), not because the instance is.

**`__slots__ = ()` is recommended.** `SimpleConstant` declares it, and a class that declares it as well gives
instances without a `__dict__`, which refuse an attribute that is not theirs (`age.foo = 1` raises
`AttributeError`). A class that leaves it out still works; its instances simply have a `__dict__`. See the
[atom class](metadata/README_CONSTANT_ATOM_CLASS.md).

```python
class Age(SimpleConstant):
    __slots__ = ()
    _type = int
    _default = 0
```

[▲ Back to top](#-table-of-contents)

---

### `_validate`

The rule of the constant: override it in a subclass. The default accepts every value.

**Parameters:**
* `value` (*Any*): The value to judge. It has already passed the type check.
* `return_bool` (*bool*, keyword-only, default `False`): The mode the caller asked for; pass it on to
  `bool_or_raise_validate_error`.

**Returns:**
* `False` to reject the value; `True` or `None` to accept it.

**Raises:**
* Whatever it wants: an exception derived from `SimpleBaseError` passes through `validate` unchanged;
  any other exception is wrapped in `CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Percent(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return 0 <= value <= 100

Percent.is_valid(50)               # -> True
Percent.is_valid(150)              # -> False
Percent.validate(150)              # -> raises: CONSTANT_VALIDATE_REJECTED_VALUE_ERROR — the rule returned False
```

**The signature is a contract.** It is checked when the class is written: the names (`cls`, `value`,
`return_bool`), one positional parameter after `cls`, `return_bool` keyword-only with the default `False`,
no `*args` or `**kwargs`. The defaults may be left out; the contract writes them into the function (the
function of the author is changed in place, and doing it again changes nothing). The annotations are
the author's own and are **not checked**. The checks are described in
[`process_classmethod`](metadata/README_CONSTANT_CLASSMETHOD.md).

**The default has to pass.** The rule is run once with `_default` when the class is written; a rule that
rejects its own default ends the definition with `CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR`.

💡 What counts is what the rule **returns**, not what it is annotated with: `-> None`, `-> bool` and no
annotation at all are all accepted, as long as the result is `True`, `False` or `None`.

[▲ Back to top](#-table-of-contents)

---

### `validate_type`

Checks that a value is an instance of the constant's type, and nothing else.

**Parameters:**
* `value` (*Any*): The value to check.
* `return_bool` (*bool*, keyword-only, default `False`): Return `False` instead of raising.

**Returns:**
* `True` for a value of the right type; `False` for another type when `return_bool` is set.

**Raises:**
* `SimpleRuntimeError` (`CONSTANT_VALUE_NOT_OF_TYPE_ERROR`, also a `TypeError`): The value has another type.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

Age.validate_type(5)                         # -> True
Age.validate_type("5", return_bool=True)     # -> False
Age.validate_type(True)                      # -> True   a bool is an int in Python
Age.validate_type("5")                       # -> raises: CONSTANT_VALUE_NOT_OF_TYPE_ERROR — a str is not an int
```

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_type(
    cls: "SimpleConstantProtocol",
    value: Any,
    *,
    return_bool: bool = False,
) -> bool | NoReturn:
    """Check that a value is an instance of the constant's type.

    Args:
        cls: The constant class.
        value: The value to check.
        return_bool: Return `False` instead of raising.

    Returns:
        `True` for a value of the right type; `False` for another type when `return_bool` is set.
    """

    # 1. The right type: done
    if isinstance(value, cls.meta.value_type):
        return True

    # 2. Boolean mode: just say no
    if return_bool:
        return False

    # 3. The card
    raise_type_error(cls, value)
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `validate`

Validates a value: its type first, then the rule `_validate`. The rule runs only when the type passed.

**Parameters:**
* `value` (*Any*): The value to validate.
* `return_bool` (*bool*, keyword-only, default `False`): Return `False` instead of raising.

**Returns:**
* `True` for a valid value; `False` for an invalid one when `return_bool` is set. Never `None`: a rule
  that returned `None` gives `True`.

**Raises:**
* `SimpleRuntimeError` (`CONSTANT_VALUE_NOT_OF_TYPE_ERROR`, also a `TypeError`): The type is wrong.
* `SimpleRuntimeError` (`CONSTANT_VALIDATE_REJECTED_VALUE_ERROR`, also a `ValueError`): The rule returned
  `False`. The fix of the card shows the code of the rule.
* `SimpleRuntimeError` (`CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR`, also a `ValueError`): The rule rejected
  the value through `bool_or_raise_validate_error`.
* `SimpleRuntimeError` (`CONSTANT_VALIDATE_INVALID_RETURN_ERROR`, also a `TypeError`): The rule returned
  something other than `True`, `False` or `None` (in the boolean mode this is `False`).
* `SimpleRuntimeError` (`CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR`, also an instance of the
  intercepted exception's type): The rule raised an exception that is not a `SimpleBaseError`.
* Any `SimpleBaseError` the rule raised on purpose, unchanged.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Ratio(SimpleConstant):
    _type = int
    _default = 1

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return 100 / value > 1

Ratio.validate(10)                           # -> True
Ratio.validate(1000, return_bool=True)       # -> False
Ratio.validate(1000)                         # -> raises: CONSTANT_VALIDATE_REJECTED_VALUE_ERROR — the rule returned False
Ratio.validate(0, return_bool=True)          # -> False   the rule raised; in the boolean mode that is a no
Ratio.validate(0)                            # -> raises: CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR — the rule divided by zero
```

<details>
<summary>🔍 Under the hood</summary>

```python
def validate(
    cls: "SimpleConstantProtocol",
    value: Any,
    *,
    return_bool: bool = False,
) -> bool | NoReturn:
    """Validate a value: first its type, then the user's rule `_validate`.

    Args:
        cls: The constant class.
        value: The value to validate.
        return_bool: Return `False` instead of raising.

    Returns:
        `True` for a valid value; `False` for an invalid one when `return_bool` is set. A rule that answers with
        something other than `True`, `False` or `None` is a mistake: a card, or `False` in the boolean mode.
    """

    # 1. Both checks in one expression; the rule runs only after the type check passed
    try:
        result = (
            cls.validate_type(value, return_bool=return_bool)
            and cls.meta.validate(value, return_bool=return_bool)
        )

    # 2. An exception inside the checks
    except Exception as e:
        # 2.1 Boolean mode: an exception means the value is not valid
        if return_bool:
            return False

        # 2.2 The user raised a library error on purpose: let it through
        if isinstance(e, SimpleBaseError):
            raise

        # 2.3 Any other exception is wrapped in a card
        raise_unexpected_validation_error(cls, value, e)

    # 3. `True` and `None` accept the value
    if result is True or result is None:
        return True

    # 4. `False` rejects it
    if result is False:
        if return_bool:
            return False
        raise_validation_error(cls, value)

    # 5. Anything else is a mistake in the rule
    if return_bool:
        return False
    raise_invalid_return_error(cls, value, result)
```

</details>

**Which exception you can catch.** Each card is also an instance of a standard exception: a wrong type is a
`TypeError`, a rejected value a `ValueError`, and an unexpected exception keeps its own type (the card of a
division by zero is also a `ZeroDivisionError`). `except SimpleRuntimeError` catches them all.

[▲ Back to top](#-table-of-contents)

---

### `is_valid`

Tells whether a value is valid, without raising: `validate` in the boolean mode.

**Parameters:**
* `value` (*Any*): The value to check.

**Returns:**
* `True` for a valid value, otherwise `False`.

**Raises:**
* Nothing: every failure, including an exception inside the rule, is `False`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return 0 <= value <= 150

Age.is_valid(30)                   # -> True
Age.is_valid(200)                  # -> False
Age.is_valid("30")                 # -> False
Age.is_valid(None)                 # -> False
```

**Under the hood:**
```python
@classmethod
def is_valid(
    cls: "SimpleConstantProtocol",
    value: Any,
) -> bool:
    """Tell whether a value is valid, without raising.

    Args:
        value: The value to check.

    Returns:
        `True` for a valid value, otherwise `False`.
    """
    return cls.validate(value, return_bool=True)
```

[▲ Back to top](#-table-of-contents)

---

### `normalize`

Returns the value that may be stored: the default for `None` (if asked), otherwise the validated value.
The setter of an instance calls it with `process_none=True`.

**Parameters:**
* `value` (*Any*): The value to normalize.
* `process_none` (*bool*, keyword-only, default `False`): Replace `None` with the default instead of raising.

**Returns:**
* The default for `None` when `process_none` is set; otherwise **the value itself**: at once when it has the
  the type of the default and equals it, after it passed `validate` in any other case.

**Raises:**
* `SimpleRuntimeError` (`CONSTANT_VALUE_IS_NONE_ERROR`, also a `ValueError`): The value is `None` and
  `process_none` is not set.
* The errors of `validate` for any other invalid value.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

Age.normalize(42)                            # -> 42
Age.normalize(None, process_none=True)       # -> 0
Age.normalize(None)                          # -> raises: CONSTANT_VALUE_IS_NONE_ERROR — None is not a value
Age.normalize("42")                          # -> raises: CONSTANT_VALUE_NOT_OF_TYPE_ERROR — a str is not an int
```

<details>
<summary>🔍 Under the hood</summary>

```python
def normalize(
    cls: "SimpleConstantProtocol",
    value: Any,
    *,
    process_none: bool = False,
) -> Any:
    """Return the value to store: the default for `None` (if asked), otherwise the validated value.

    Args:
        cls: The constant class.
        value: The value to normalize.
        process_none: Replace `None` with the default instead of raising.

    Returns:
        The default for `None` (if asked), otherwise the value itself after it passed validation.
    """

    # 1. `None` is never stored
    if value is None:
        if process_none:
            return cls.meta.default
        raise_missing_value_error(cls)

    # 2. A value of the type of the default that equals it needs no validation
    default = cls.meta.default
    try:
        if type(value) is type(default) and value == default:
            return value
    except Exception:
        pass

    # 3. Anything else is validated
    cls.validate(value)

    # 4. The value
    return value
```

</details>

**The default shortcut.** A value of **exactly** the type of the default that equals it is not validated again (the
default was checked when the class was written). The type is compared first, because equality alone would let
another type through (`0 == 0.0`, `1 == True`); such a value is validated like any other. The value that comes
back is the value that went in, never a replacement.

💡 A `bool` is an `int` in Python, so an `int` constant accepts `True` and `False` as values, and
`normalize(False)` returns `False` unchanged. Python's own rule, not one of this library: `isinstance(True, int)` is
`True`. Note the difference at the setter: the new value is compared with the stored one **by type and by
value**, so assigning `True` to an instance that holds `1` is a change, and so is `0.0` after `-0.0`.

---

### `bool_or_raise_validate_error`

Says no from inside `_validate`, in either mode: it returns `False`, or raises a card with your reason.

**Parameters:**
* `value` (*Any*): The rejected value.
* `problem` (*str*): What is wrong with the value, in your words.
* `return_bool` (*bool*, keyword-only, default `False`): Return `False` instead of raising; pass on the
  `return_bool` your `_validate` received.

**Returns:**
* `False` when `return_bool` is set.

**Raises:**
* `SimpleRuntimeError` (`CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR`, also a `ValueError`): In the exception
  mode, with `problem` as the problem of the card.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        if value < 0:
            return cls.bool_or_raise_validate_error(value, "an age is never negative", return_bool=return_bool)
        return value <= 150

Age.validate(-1, return_bool=True)           # -> False
Age.validate(-1)                             # -> raises: CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR — an age is never negative
Age.validate(200)                            # -> raises: CONSTANT_VALIDATE_REJECTED_VALUE_ERROR — the rule returned False
```

<details>
<summary>🔍 Under the hood</summary>

```python
def bool_or_raise_validate_error(
    cls: "SimpleConstantProtocol",
    value: Any,
    problem: str,
    *,
    return_bool: bool = False,
) -> bool:
    """Return `False`, or raise a validation error with the given problem.

    Args:
        cls: The constant class.
        value: The rejected value.
        problem: What was wrong with the value.
        return_bool: Return `False` instead of raising.
    """

    # 1. Boolean mode: just say no
    if return_bool:
        return False

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR",
        label="value",
        value=value,
        expected=f"A valid configuration for '{cls.__name__}'.",
        problem=problem,
        how_to_fix=(
            f"Ensure that the data provided to '{cls.__name__}' meets the validation criteria.",
            f"The expected base type or format is '{format_type_name(cls._type)}'.",
        ),
        context=f"Triggered inside custom validation of '{cls.__name__}'.",
        exception=ValueError,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 7 items

| Item                           | Kind                  | Returns                     | Raises                                   |
|--------------------------------|-----------------------|-----------------------------|------------------------------------------|
| `SimpleConstant`               | core class            | an instance, when a subclass is called | `SimpleDefinitionError`, `SimpleInitializationError` |
| `_validate`                    | classmethod to override | `bool \| None`            | what the rule raises                     |
| `validate_type`                | classmethod           | `bool`                      | `SimpleRuntimeError`                     |
| `validate`                     | classmethod           | `bool`                      | `SimpleRuntimeError`                     |
| `is_valid`                     | classmethod           | `bool`                      | —                                        |
| `normalize`                    | classmethod           | the value                   | `SimpleRuntimeError`                     |
| `bool_or_raise_validate_error` | classmethod           | `False`                     | `SimpleRuntimeError`                     |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

The methods of `SimpleConstant` (their logic lives in the private folder `_methods/`) raise these cards when
a value is checked, so all of them are `SimpleRuntimeError`. The errors of writing the class are on the pages
of the [type and default](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#errors-of-this-package), the
[classmethod](metadata/README_CONSTANT_CLASSMETHOD.md#errors-of-this-package) and the
[metadata](README_CONSTANT_SIMPLE_CONSTANT_METADATA.md#errors-of-this-package).

| Error name                                     | Class                | Wraps                    | Raised by                       | When                                                         |
|------------------------------------------------|----------------------|--------------------------|---------------------------------|--------------------------------------------------------------|
| `CONSTANT_VALUE_NOT_OF_TYPE_ERROR`             | `SimpleRuntimeError` | `TypeError`              | `validate_type`, `validate`     | The value is not an instance of `_type`.                     |
| `CONSTANT_VALIDATE_REJECTED_VALUE_ERROR`       | `SimpleRuntimeError` | `ValueError`             | `validate`                      | `_validate` returned `False`.                                |
| `CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR` | `SimpleRuntimeError` | the intercepted exception | `validate`                     | `_validate` raised an exception that is not a `SimpleBaseError`. |
| `CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR`     | `SimpleRuntimeError` | `ValueError`             | `bool_or_raise_validate_error`  | The rule rejected the value with a reason.                   |
| `CONSTANT_VALIDATE_INVALID_RETURN_ERROR`       | `SimpleRuntimeError` | `TypeError`              | `validate`                      | `_validate` returned something other than `True`, `False` or `None`. |
| `CONSTANT_VALUE_IS_NONE_ERROR`                 | `SimpleRuntimeError` | `ValueError`             | `normalize`                     | The value is `None` and `process_none` is not set.           |

[⬅️ Back to main README](../README.md#-the-simpleconstant-class--one-value-one-type-one-rule)
