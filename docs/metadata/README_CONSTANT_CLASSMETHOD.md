# 🔍 `constant/metadata/init_processors/methods` — Checking a Classmethod

**A classmethod that a class declares is held to a contract: its name, its parameters and defaults, and one
dry run of it — all checked when the class is written.**

`methods/` holds `process_classmethod`, a general checker of "a classmethod with this signature". The
constant layer uses it once, for the rule `_validate`; a layer above uses it for its own methods (it is part
of the [shared API](../README_CONSTANT_SHARED_API.md)). The checker runs in four steps, each in a folder of
`verifiers/`, and every card it raises ends with the expected shape of the method.

```python
from simplibs.constant.shared_api import process_classmethod
```

| Step | Verifier                          | What it checks                                                     |
|------|-----------------------------------|--------------------------------------------------------------------|
| 1    | `verify_classmethod`              | the name holds a callable, and a `@classmethod`                     |
| 2    | `verify_params`                   | the parameter names and their order, the positional count, no `*args` or `**kwargs` |
| 3    | `verify_defaults`                 | the defaults the method wrote itself (the contract fills in the rest) |
| 4    | `verify_calculation`              | one run with a test value: no exception, the right return type, and the caller's own check |

Steps 2 and 3 run only when the class defines the method in its own body (step 3 only when the method wrote a default). An inherited method was checked
in the class that defined it, so only the dry run is repeated, with the values of the new class.

A layer that brings its own `classmethod_verifier` may also answer `(False, UNSET)`: its method is optional and the class does
not define it. `process_classmethod` then returns at once (`UNSET`, or `(UNSET, UNSET)` when `return_calculated_value` is set),
with no checks and no dry run. The constant layer never does this: `SimpleConstant` always defines `_validate`.

---

## A note on the contract of `_validate`

`SimpleConstantMetadata` calls the checker with this contract:

| Part                       | Value                                                    |
|----------------------------|----------------------------------------------------------|
| parameters                 | `cls`, `value`, then keyword-only `return_bool`          |
| positional parameters      | 2 (`cls` and `value`)                                    |
| defaults                   | none positional; `return_bool=False`                     |
| return type of the dry run | `bool \| None`                                            |
| dry run                    | `_validate(_default, return_bool=True)`                   |
| check of the result        | `validate_default_is_accepted_by_rule`: `False` ends the definition |
| hint for a wrong result    | “return `True` or `None` to accept, `False` to reject” (`return_hint`) |

## A note on what the contract writes into the method

The method may leave out its defaults. After the checks, the checker **writes** the expected defaults into
the function of the author: `__defaults__` and `__kwdefaults__` are replaced. What the method declared itself
is checked first: a default has to equal the expected one. The function is changed in place and doing it
again changes nothing (it is idempotent), so a class checked twice, or two classes that share the function,
end up the same.

## A note on annotations

The annotations of the method are **not checked and not changed**: they are the author's own, and `value: int`
or `-> None` is accepted. The contract is enforced where it matters: by the names and the count of the
parameters, by the defaults, and by the **type of the result of the dry run** (and of every later run, by
`validate`). Only the names are strict, so an author who wants the annotations of the contract writes them
and a type checker reads them.

## A note on the class named in the cards

The cards name the class that is being written (`owner_class`) and the method (`method_name`), which every
verifier gets as arguments, so a card names the class even for a method that is not a `@classmethod` and
therefore is not bound.

---

## 🧭 Table of Contents

* [`process_classmethod`](#process_classmethod)
* [`verify_classmethod`](#verify_classmethod)
* [`verify_params`](#verify_params)
* [`verify_defaults`](#verify_defaults)
* [`verify_calculation`](#verify_calculation)
* [`validate_method_is_callable`, `validate_method_is_classmethod`](#validate_method_is_callable-validate_method_is_classmethod)
* [`exception_info_for_classmethod`](#exception_info_for_classmethod)
* [`expected_structure_for_classmethod`](#expected_structure_for_classmethod)
* [Quick reference — all 9 functions](#quick-reference--all-9-functions)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-metadatainit_processorsmethods--checking-a-classmethod)

---

### `process_classmethod`

Verifies a classmethod of a class against its contract and runs it once.

**Parameters:**

| Parameter                    | Type                         | Description                                                        |
|------------------------------|------------------------------|--------------------------------------------------------------------|
| `method_name`                | `str`                        | The name of the classmethod (`_validate`).                         |
| `expected_params`            | `tuple[str, ...]`            | The parameter names, in order, `cls` first.                        |
| `expected_args_params_count` | `int`                        | How many of them are positional, `cls` included.                   |
| `expected_args_defaults`     | `tuple`                      | The defaults of the positional parameters after `cls`.             |
| `expected_kwargs_defaults`   | `dict[str, Any]`             | The defaults of the keyword-only parameters.                       |
| `expected_return_type`       | `type \| UnionType`           | The type the result of the dry run must have.                      |
| `owner_class`                | `SimpleClassLike`            | The class that is being written.                                   |
| `test_value`                 | `tuple`, default `()`        | The arguments of the dry run.                                      |
| `test_kwargs`                | `dict[str, Any] \| None`     | The keyword arguments of the dry run (`_validate` runs with `return_bool=True`). |
| `return_hint`                | `str`, default `""`          | A line the caller adds to the fix of a wrong result type; empty adds nothing. |
| `return_calculated_value`    | `bool`, default `False`      | Also return the result of the dry run.                             |
| `outcome_verifier`           | `Callable \| None`            | A further check of the result, called with `(result, owner_class, bound_method)`. |
| `classmethod_verifier`       | `Callable \| None`            | Replaces `verify_classmethod` (for a layer that finds its methods differently). Returns `(need_validations, bound_method)`, or `(False, UNSET)` for an optional method that is not defined. |

**Returns:**
* The bound method, or `(bound_method, result)` when `return_calculated_value` is set.
* `UNSET`, or `(UNSET, UNSET)`, when the `classmethod_verifier` reported that there is no method.

**Raises:**
* `SimpleDefinitionError`: the eleven errors of this page, see [the table](#errors-of-this-package), and
  whatever the `outcome_verifier` raises.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.shared_api import process_classmethod

class Price(SimpleConstant):
    _type = int
    _default = 10

    @classmethod
    def _rounded(cls, value):
        return value // 10 * 10

method, result = process_classmethod(
    method_name="_rounded", expected_params=("cls", "value"), expected_args_params_count=2,
    expected_args_defaults=(), expected_kwargs_defaults={},
    expected_return_type=int, owner_class=Price, test_value=(25,), return_calculated_value=True,
)
result                                             # -> 20
method(37)                                         # -> 30
```

<details>
<summary>🔍 Under the hood</summary>

```python
def process_classmethod(
    method_name: str,
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    expected_args_defaults: tuple[Any, ...],
    expected_kwargs_defaults: dict[str, Any],
    expected_return_type: type | UnionType,
    owner_class: "SimpleClassLike",
    test_value: tuple = (),
    test_kwargs: dict[str, Any] | None = None,
    return_hint: str = "",
    return_calculated_value: bool = False,
    outcome_verifier: Callable | None = None,
    classmethod_verifier: Callable | None = None,
) -> Any:
    """Verify a classmethod of a class against its contract and run it once.

    Args:
        method_name: Name of the classmethod (for example `_validate`).
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.
        expected_args_defaults: Defaults of the positional parameters.
        expected_kwargs_defaults: Defaults of the keyword-only parameters.
        expected_return_type: The type the result of the method must have.
        owner_class: The class that defines the method.
        test_value: Positional arguments for the dry run.
        test_kwargs: Keyword arguments for the dry run.
        return_hint: A line for the fix of a wrong result type; empty for none.
        return_calculated_value: Also return the result of the dry run.
        outcome_verifier: A check of the result, run after the type check.
        classmethod_verifier: Replaces `verify_classmethod`. Returns `(need_validations, bound_method)`, or
            `(False, UNSET)` when there is nothing to verify and run (an optional method that is not defined).

    Returns:
        The bound method (and the result of the dry run if asked). `UNSET` (and `UNSET`) when the verifier
        reported that there is no method.
    """

    # 1. Is the method a classmethod?
    need_validations, bound_method = (classmethod_verifier or verify_classmethod)(
        method_name=method_name,
        owner_class=owner_class,
        expected_params=expected_params,
        expected_args_params_count=expected_args_params_count,
    )

    # 2. Nothing to verify: a layer's optional method that is not defined
    if bound_method is UNSET:
        return (UNSET, UNSET) if return_calculated_value else UNSET

    # 3. The class defines the method itself: check its signature
    if need_validations:
        # 3.1 Parameter names, count and placeholders
        verify_params(
            owner_class=owner_class,
            method_name=method_name,
            expected_params=expected_params,
            expected_args_params_count=expected_args_params_count,
            bound_method=bound_method,
        )

        # 3.2 The function behind the method
        func = bound_method.__func__

        # 3.3 Check the defaults the method declares, then inject the contract
        if func.__defaults__ or func.__kwdefaults__:
            verify_defaults(
                owner_class=owner_class,
                method_name=method_name,
                bound_method=bound_method,
                expected_params=expected_params,
                expected_args_params_count=expected_args_params_count,
                expected_args_defaults=expected_args_defaults,
                expected_kwargs_defaults=expected_kwargs_defaults,
            )
        func.__defaults__ = expected_args_defaults
        func.__kwdefaults__ = expected_kwargs_defaults

    # 4. Run the method once with the test value
    calculated_value = verify_calculation(
        owner_class=owner_class,
        method_name=method_name,
        bound_method=bound_method,
        test_value=test_value,
        expected_return_type=expected_return_type,
        test_kwargs=test_kwargs,
        return_hint=return_hint,
        outcome_verifier=outcome_verifier,
    )

    # 5. The result
    if return_calculated_value:
        return bound_method, calculated_value
    return bound_method
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `verify_classmethod`

Step 1: checks that the name holds a callable `@classmethod`, and tells whether its signature has to be checked.

**Parameters:**
* `method_name` (*str*): The name of the method.
* `owner_class` (*SimpleClassLike*): The class that should define it.
* `expected_params` (*tuple[str, ...]*): The parameter names, for the example in the card.
* `expected_args_params_count` (*int*): The positional count, for the example in the card.

**Returns:**
* `tuple[bool, bound method]`: `(True, method)` when the class defines a classmethod itself;
  `(False, method)` when the method is inherited.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_METHOD_NOT_CALLABLE_ERROR`): The name holds something that is not callable.
* `SimpleDefinitionError` (`CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR`): The name holds a plain function or a `staticmethod`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

def rule(cls, value, *, return_bool=False):
    return True

class Plain(SimpleConstant):
    _type = int
    _default = 0
    _validate = rule               # -> raises: CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR — `@classmethod` is missing
```

<details>
<summary>🔍 Under the hood</summary>

```python
def verify_classmethod(
    method_name: str,
    owner_class: "SimpleClassLike",
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
) -> tuple[bool, "ClassMethodProtocol"]:
    """Check that the class defines the method as a classmethod.

    Args:
        method_name: Name of the method.
        owner_class: The class that should define it.
        expected_params: The parameter names, for the example in the fix.
        expected_args_params_count: Positional parameters, for the example in the fix.

    Returns:
        `(need_validations, bound_method)`: `True` when the class defines it itself. A wrong attribute ends in a card.
    """

    # 1. The raw attribute and the bound method
    raw_method = owner_class.__dict__.get(method_name, UNSET)
    bound_method = getattr(owner_class, method_name)

    # 2. Not defined here: the inherited method is already verified
    if raw_method is UNSET:
        return False, bound_method

    # 3. Defined as a classmethod: its signature has to be checked
    if isinstance(raw_method, classmethod):
        return True, bound_method

    # 4. Anything else is wrong: collect the facts
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 5. The checks; one of them always raises
    validate_method_is_callable(raw_method, exception_info, expected_structure)
    validate_method_is_classmethod(raw_method, exception_info, expected_structure)
```

</details>

💡 There is no “method not defined” card: the base class of the layer always defines the method, so the
name is always found, at least as an inherited one.

[▲ Back to top](#-table-of-contents)

---

### `verify_params`

Step 2: checks the parameter names and their order, the number of positional parameters, and that there is
no `*args` or `**kwargs`. The signature is read from the code object, and a matching method costs one
comparison.

**Parameters:**
* `expected_params` (*tuple[str, ...]*): The parameter names, in order.
* `expected_args_params_count` (*int*): How many of them are positional.
* `bound_method` (*ClassMethodProtocol*): The method bound to its class.

**Returns:**
* `None`.

**Raises (in this order):**
* `SimpleDefinitionError` (`CONSTANT_METHOD_PARAMS_MISMATCH_ERROR`): The names or their order differ.
* `SimpleDefinitionError` (`CONSTANT_METHOD_ARGS_COUNT_ERROR`): The names agree, but a keyword-only
  parameter is positional (or the reverse).
* `SimpleDefinitionError` (`CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR`): The method has `*args` or `**kwargs`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Renamed(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, number, *, return_bool=False):
        return True                # -> raises: CONSTANT_METHOD_PARAMS_MISMATCH_ERROR — the parameter is called `value`

class Positional(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, return_bool=False):
        return True                # -> raises: CONSTANT_METHOD_ARGS_COUNT_ERROR — `return_bool` is keyword-only
```

<details>
<summary>🔍 Under the hood</summary>

```python
def verify_params(
    owner_class: "SimpleClassLike",
    method_name: str,
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    bound_method: "ClassMethodProtocol",
) -> None:
    """Check the parameter names, their count and the absence of `*args` and `**kwargs`.

    Args:
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.
        bound_method: The method bound to its class.
    """

    # 1. Read the signature from the code object
    code = bound_method.__func__.__code__
    total_params_count = code.co_argcount + code.co_kwonlyargcount
    method_params = code.co_varnames[:total_params_count]
    has_varargs = bool(code.co_flags & 0x04)
    has_varkwargs = bool(code.co_flags & 0x08)

    # 2. Fast path: everything matches
    if (
        not has_varargs
        and not has_varkwargs
        and code.co_argcount == expected_args_params_count
        and method_params == expected_params
    ):
        return

    # 3. A mismatch: collect the facts
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 4. The checks, which end in a card
    validate_method_param_match_expected(
        method_params,
        expected_params,
        exception_info,
        expected_structure,
    )
    validate_method_has_exact_args_count(
        expected_args_params_count,
        code.co_argcount,
        exception_info,
        expected_structure,
    )
    validate_method_not_use_param_placeholders(
        has_varargs,
        has_varkwargs,
        exception_info,
        expected_structure,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `verify_defaults`

Step 3: checks the defaults that the method declared itself. Called only when the function of the method has
at least one default (`__defaults__` or `__kwdefaults__`). Annotations are not looked at.

**Parameters:**
* `owner_class` (*SimpleClassLike*): The class that defines the method.
* `method_name` (*str*): The name of the method in the class.
* `bound_method` (*ClassMethodProtocol*): The method bound to its class.
* `expected_params` (*tuple[str, ...]*): The parameter names, in order.
* `expected_args_params_count` (*int*): How many of them are positional.
* `expected_args_defaults` (*tuple*): The defaults of the positional parameters.
* `expected_kwargs_defaults` (*dict*): The defaults of the keyword-only parameters.

**Returns:**
* `None`.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR`): A positional parameter has a
  default the contract does not have.
* `SimpleDefinitionError` (`CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR`): A positional default differs from
  the contract.
* `SimpleDefinitionError` (`CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR`): A keyword-only default differs
  from the contract.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Loud(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=True):    # -> raises: CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR — the contract says `False`
        return True

class Annotated(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value: int, *, return_bool: bool = False) -> None:   # annotations are the author's own: accepted
        return True

Annotated.validate(3)                                  # -> True
```

<details>
<summary>🔍 Under the hood</summary>

```python
def verify_defaults(
    owner_class: "SimpleClassLike",
    method_name: str,
    bound_method: "ClassMethodProtocol",
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
    expected_args_defaults: tuple[Any, ...],
    expected_kwargs_defaults: dict[str, Any],
) -> None:
    """Check the defaults that the method declares itself.

    Args:
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        bound_method: The method bound to its class.
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.
        expected_args_defaults: Defaults of the positional parameters.
        expected_kwargs_defaults: Defaults of the keyword-only parameters.
    """

    # 1. The function behind the method
    func = bound_method.__func__

    # 2. Fast path: the method declares exactly the defaults of the contract
    if (
        (func.__defaults__ or ()) == expected_args_defaults
        and (func.__kwdefaults__ or {}) == expected_kwargs_defaults
    ):
        return

    # 3. A difference: the facts for the messages
    exception_info = exception_info_for_classmethod(owner_class, method_name)
    expected_structure = expected_structure_for_classmethod(
        owner_class,
        method_name,
        expected_params,
        expected_args_params_count,
    )

    # 4. Defaults of positional parameters, if any
    if func.__defaults__:
        validate_args_defaults(
            expected_args_defaults,
            expected_params,
            expected_args_params_count,
            bound_method,
            exception_info,
            expected_structure,
        )

    # 5. Defaults of keyword-only parameters, if any
    if func.__kwdefaults__:
        validate_kwargs_defaults(
            expected_kwargs_defaults,
            bound_method,
            exception_info,
            expected_structure,
        )
```

</details>

**The parts.** The three checks live in the private folder `_validations/`: `validate_args_defaults` (with
`validate_args_default_is_allowed` and `validate_args_default_matches`) and `validate_kwargs_defaults`. Python
gives positional defaults to the **last** positional parameters, so `validate_args_defaults` names each default
by counting from the end. When the declared defaults already equal the contract the function returns at once;
the text of a card is built only when a default differs.

[▲ Back to top](#-table-of-contents)

---

### `verify_calculation`

Step 4: runs the method once with the test value and checks what it returns.

**Parameters:**
* `bound_method` (*ClassMethodProtocol*): The method bound to its class.
* `test_value` (*tuple*): The arguments of the dry run.
* `expected_return_type` (*type | UnionType*): The type the result must have.
* `owner_class` (*SimpleClassLike*): The class that is being written.
* `outcome_verifier` (*Callable | None*, default `None`): A further check, called with
  `(result, owner_class, bound_method)`.

**Returns:**
* The result of the dry run.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_METHOD_DRY_RUN_RAISED_ERROR`, also an instance of the intercepted
  exception's type): The method raised.
* `SimpleDefinitionError` (`CONSTANT_METHOD_RETURN_TYPE_ERROR`, also a `TypeError`): The result is not an
  instance of `expected_return_type`.
* Whatever the `outcome_verifier` raises.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Chatty(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return "yes"               # -> raises: CONSTANT_METHOD_RETURN_TYPE_ERROR — the rule returns bool or None

class Fragile(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return 10 / value > 1      # -> raises: CONSTANT_METHOD_DRY_RUN_RAISED_ERROR — the default 0 divides by zero
```

<details>
<summary>🔍 Under the hood</summary>

```python
def verify_calculation(
    owner_class: "SimpleClassLike",
    method_name: str,
    bound_method: "ClassMethodProtocol",
    test_value: tuple,
    expected_return_type: type | UnionType,
    test_kwargs: dict[str, Any] | None = None,
    return_hint: str = "",
    outcome_verifier: Callable | None = None,
) -> Any:
    """Run the method once with the test value and check what it returns.

    Args:
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        bound_method: The method bound to its class.
        test_value: The positional arguments of the dry run.
        expected_return_type: The type the result must have.
        test_kwargs: The keyword arguments of the dry run.
        return_hint: A line for the fix of a wrong result type; empty for none.
        outcome_verifier: A further check of the result.

    Returns:
        The result of the dry run.
    """

    # 1. The dry run
    try:
        calculate_result = bound_method(*test_value, **(test_kwargs or {}))
    except Exception as e:
        raise_method_raised_exceptions(e, owner_class, method_name)

    # 2. The type of the result
    if not isinstance(calculate_result, expected_return_type):
        raise_method_return_invalid_outcome_type(
            calculate_result,
            expected_return_type,
            owner_class,
            method_name,
            return_hint,
        )

    # 3. A further check by the caller
    if outcome_verifier is not None:
        outcome_verifier(
            calculate_result,
            owner_class,
            bound_method,
        )

    # 4. The result
    return calculate_result
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `validate_method_is_callable`, `validate_method_is_classmethod`

Two checks of step 1, each a quiet exit for a good value and a card for a bad one. Part of the
[shared API](../README_CONSTANT_SHARED_API.md), so a layer that brings its own `classmethod_verifier` can
use them.

| Function                         | Arguments                                                       | Card for a failure                          |
|----------------------------------|-----------------------------------------------------------------|---------------------------------------------|
| `validate_method_is_callable`    | `raw_method`, `exception_info`, `expected_structure`            | `CONSTANT_METHOD_NOT_CALLABLE_ERROR` (`TypeError`) |
| `validate_method_is_classmethod` | `raw_method`, `exception_info`, `expected_structure`            | `CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR` (`TypeError`) |

`raw_method` is the attribute as it stands in the class `__dict__` (a `classmethod` object, not the bound
method); `exception_info` and `expected_structure` come from the two helpers below.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.shared_api import (
    validate_method_is_callable, validate_method_is_classmethod,
    exception_info_for_classmethod, expected_structure_for_classmethod,
)

class Age(SimpleConstant):
    _type = int
    _default = 0

info = exception_info_for_classmethod(Age, "_rounded")
structure = expected_structure_for_classmethod(Age, "_rounded", ("cls", "value"), 2)

validate_method_is_callable(len, info, structure)          # -> None
validate_method_is_callable(5, info, structure)            # -> raises: CONSTANT_METHOD_NOT_CALLABLE_ERROR — an int is not callable
validate_method_is_classmethod(len, info, structure)       # -> raises: CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR — `@classmethod` is missing
```

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_method_is_callable(
    raw_method: Any,
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the declared method is callable.

    Args:
        raw_method: The raw attribute from the class `__dict__`.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a non-callable reaches the card
    if not callable(raw_method):
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_NOT_CALLABLE_ERROR",
            label=method_name,
            value=raw_method,
            problem=f"'{class_name}.{method_name}' is not callable.",
            expected="A callable classmethod.",
            how_to_fix=(
                f"Ensure '{method_name}' is defined as a function.",
                "Verify it was not overwritten by a data attribute.",
            ) + expected_structure,
            context=context,
            exception=TypeError,
        )
```

```python
def validate_method_is_classmethod(
    raw_method: Any,
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the declared method is decorated with `@classmethod`.

    Args:
        raw_method: The raw attribute from the class `__dict__`.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a plain function reaches the card
    if not isinstance(raw_method, classmethod):
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR",
            label=method_name,
            value=raw_method,
            problem=f"'{class_name}.{method_name}' is not a classmethod.",
            expected="A method decorated with '@classmethod'.",
            how_to_fix=(
                f"Add '@classmethod' to '{method_name}'.",
                "Without this decorator, the system cannot bind the method correctly.",
            ) + expected_structure,
            context=context,
            exception=TypeError,
        )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `exception_info_for_classmethod`

Collects what the method cards share: the class name, the method name and the context line.

**Parameters:**
* `owner_class` (*SimpleClassLike*): The class that defines (or should define) the method.
* `method_name` (*str*): The name the method has in the class, for example `_validate`.

**Returns:**
* `tuple[str, str, str]`: `(class_name, method_name, context)`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.shared_api import exception_info_for_classmethod

class Age(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0

exception_info_for_classmethod(Age, "_validate")
# -> ('Age', '_validate', 'Metadata validation for: Age._validate')
```

<details>
<summary>🔍 Under the hood</summary>

```python
def exception_info_for_classmethod(
    owner_class: "SimpleClassLike",
    method_name: str,
) -> tuple[str, str, str]:
    """Collect what the method errors share: the class name, the method name and the context.

    Args:
        owner_class: The class that defines (or should define) the method.
        method_name: The name the method has in the class, for example `_validate`.

    Returns:
        `(class_name, method_name, context)`.
    """

    # 1. The context line
    class_name = owner_class.__name__
    context = f"Metadata validation for: {class_name}.{method_name}"
    return (
        class_name,
        method_name,
        context,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `expected_structure_for_classmethod`

Builds the lines that end every method card: an example class with the method in its expected shape.

**Parameters:**
* `owner_class` (*SimpleClassLike*): The class that defines (or should define) the method.
* `method_name` (*str*): The name the method has in the class.
* `expected_params` (*tuple[str, ...]*): The parameter names, in order.
* `expected_args_params_count` (*int*): How many of them are positional.

**Returns:**
* `tuple[str, ...]`: The lines, starting with `Expected structure:`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.shared_api import expected_structure_for_classmethod

class Age(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0

expected_structure_for_classmethod(Age, "_validate", ("cls", "value", "return_bool"), 2)[4]
# -> '    def _validate(cls, value, *, return_bool):'
```

<details>
<summary>🔍 Under the hood</summary>

```python
def expected_structure_for_classmethod(
    owner_class: "SimpleClassLike",
    method_name: str,
    expected_params: tuple[str, ...],
    expected_args_params_count: int,
) -> tuple[str, ...]:
    """Build the lines that show the expected shape of a classmethod.

    Args:
        owner_class: The class that defines (or should define) the method.
        method_name: The name the method has in the class.
        expected_params: The parameter names, in order.
        expected_args_params_count: How many of them are positional.

    Returns:
        The lines of an example class with the method.
    """

    # 1. The class and its parent, as the author wrote them
    class_name = owner_class.__name__
    class_parent = owner_class.__bases__[0].__name__

    # 2. The signature, with `*` before the keyword-only parameters
    args_params = ", ".join(expected_params[:expected_args_params_count])
    kwargs_params = ", ".join(expected_params[expected_args_params_count:])
    params_signature = (
        f"{args_params}"
        + (f", *, {kwargs_params}" if kwargs_params else "")
    )

    # 3. The example
    expected_structure = (
        "Expected structure:",
        f"class {class_name}({class_parent}):",
        "    ...",
        "    @classmethod",
        f"    def {method_name}({params_signature}):",
        "        ...",
    )
    return expected_structure
```

</details>

💡 The example derives from `owner_class.__bases__[0]`, the class the author derived from, so a layer built on
`constant` shows its own root class and this page names none of them.

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 9 functions

| Function                             | Step | Public through `shared_api` | Raises                  |
|--------------------------------------|------|-----------------------------|-------------------------|
| `process_classmethod`                | all  | yes                         | `SimpleDefinitionError` |
| `verify_classmethod`                 | 1    | no                          | `SimpleDefinitionError` |
| `verify_params`                      | 2    | no                          | `SimpleDefinitionError` |
| `verify_defaults`                  | 3    | no                          | `SimpleDefinitionError` |
| `verify_calculation`                 | 4    | no                          | `SimpleDefinitionError` |
| `validate_method_is_callable`        | 1    | yes                         | `SimpleDefinitionError` |
| `validate_method_is_classmethod`     | 1    | yes                         | `SimpleDefinitionError` |
| `exception_info_for_classmethod`     | —    | yes                         | —                       |
| `expected_structure_for_classmethod` | —    | yes                         | —                       |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

| Error name                                       | Class                   | Wraps                     | Raised by                         | When                                                       |
|--------------------------------------------------|-------------------------|---------------------------|-----------------------------------|------------------------------------------------------------|
| `CONSTANT_METHOD_NOT_CALLABLE_ERROR`             | `SimpleDefinitionError` | `TypeError`               | `verify_classmethod`              | The name holds something that is not callable.             |
| `CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR`          | `SimpleDefinitionError` | `TypeError`               | `verify_classmethod`              | The method is not decorated with `@classmethod`.           |
| `CONSTANT_METHOD_PARAMS_MISMATCH_ERROR`          | `SimpleDefinitionError` | `TypeError`               | `verify_params`                   | The parameter names or their order differ from the contract. |
| `CONSTANT_METHOD_ARGS_COUNT_ERROR`               | `SimpleDefinitionError` | `TypeError`               | `verify_params`                   | The number of positional parameters differs.               |
| `CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR`       | `SimpleDefinitionError` | `TypeError`               | `verify_params`                   | The method has `*args` or `**kwargs`.                      |
| `CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR` | `SimpleDefinitionError` | `ValueError`             | `verify_defaults`                 | A positional parameter has a default the contract has not. |
| `CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR`    | `SimpleDefinitionError` | `ValueError`              | `verify_defaults`                 | A positional default differs from the contract.            |
| `CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR`  | `SimpleDefinitionError` | `ValueError`              | `verify_defaults`                 | A keyword-only default differs from the contract.          |
| `CONSTANT_METHOD_DRY_RUN_RAISED_ERROR`           | `SimpleDefinitionError` | the intercepted exception | `verify_calculation`              | The dry run raised an exception.                           |
| `CONSTANT_METHOD_RETURN_TYPE_ERROR`              | `SimpleDefinitionError` | `TypeError`               | `verify_calculation`              | The dry run returned a value of another type.              |

[⬅️ Back to main README](../../README.md#-metadatainit_processorsmethods--checking-a-classmethod)
