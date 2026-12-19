# ⚛️ `simplibs-constant`

[![PyPI](https://img.shields.io/pypi/v/simplibs-constant)](https://pypi.org/project/simplibs-constant/)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](https://github.com/simplibs/simplibs-constant/blob/main/LICENSE)
[![tests](https://github.com/simplibs/simplibs-constant/actions/workflows/tests.yml/badge.svg)](https://github.com/simplibs/simplibs-constant/actions)

**One value of one type, with a default and a rule — declared in three lines and checked before it can be
used wrong.**

A Python library for *constants*: small classes that each describe one kind of value. You declare the
type, the default and, if you need one, a rule; the class checks all three the moment it is written, and
then validates every value you give it. Calling the class gives you an instance that holds one value,
mutable or frozen, with any mixins you add. `simplibs-constant` is the atomic layer of the object family.

```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return 0 <= value <= 150

age = Age()
age.value = 42
age.value                          # -> 42
Age.is_valid(200)                  # -> False
age.value = 200                    # -> raises: CONSTANT_VALIDATE_REJECTED_VALUE_ERROR — the rule returned False
```

> `simplibs-constant` is built on [`simplibs-base`](https://pypi.org/project/simplibs-base/), the engine of
> declarative classes, and is itself the layer that
> [`simplibs-object`](https://pypi.org/project/simplibs-object/) builds composite objects from. It depends
> only on the libraries below it.

---

## 🧭 The Core Philosophy

A value with rules usually ends up as a bare `int` plus a check somewhere else: the check is forgotten in
one place, written twice in another, and a wrong default slips through because nothing ever runs it.
`simplibs-constant` keeps the value and its rules together:

* **Declared, not coded.** `_type`, `_default` and `_validate` are the whole definition; the five
  classmethods (`validate_type`, `validate`, `is_valid`, `normalize`, `bool_or_raise_validate_error`) come
  with it.
* **Checked when the class is written.** A wrong type, a default of another type, a rule with a wrong
  signature, or a rule that rejects its own default ends the `class` statement with a card. A class that
  exists is a class that works.
* **Never `None`.** A constant always holds a value: `None` is not a type, not a default and not a value
  of it. Assigning `None` to an instance resets it to its default.
* **Two modes, one contract.** Every check raises a card, or returns `False` with `return_bool=True` —
  and in that mode nothing leaves the call, not even an exception from inside the rule.
* **A write is all or nothing.** A value is checked before anything is stored, so a refused write leaves the
  instance, and the nodes of a layer above, exactly as they were.
* **Mutable or frozen, by the call.** `Age()` can change its value; `Age(mutable=False)` cannot, and can be
  used as a key.
* **Every error is a card.** A refused value is a structured
  [`simplibs.exception`](https://pypi.org/project/simplibs-exception/) card, with a name starting with
  `CONSTANT_`, that is also the standard exception you would expect (`TypeError`, `ValueError`).

```python
from simplibs.constant import SimpleConstant

class Count(SimpleConstant):
    _type = int
    _default = "0"                 # -> raises: CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR — the default is not an int

class Positive(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value > 0           # -> raises: CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR — the rule rejects its own default
```

---

## 📦 Installation

```bash
pip install simplibs-constant
```

Requires Python 3.11+. It installs [`simplibs-base`](https://pypi.org/project/simplibs-base/),
[`simplibs-exception`](https://pypi.org/project/simplibs-exception/) and
[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/). The test kit `simplibs.constant.testing`
imports `pytest`; `pip install simplibs-constant[testing]` installs it with the library.

---

## 🚀 Quick Start in 60 Seconds

**Level 1 — Declare a constant and use it.**

```python
from simplibs.constant import SimpleConstant

class Name(SimpleConstant):
    _type = str
    _default = ""

name = Name()
name.value                         # -> ''
name.value = "Ada"
name.value                         # -> 'Ada'
name.value = None                  # None resets to the default
name.value                         # -> ''
```

**Level 2 — Add a rule, and ask before you write.**

```python
from simplibs.constant import SimpleConstant

class Percent(SimpleConstant):
    _type = int | float
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        if value < 0:
            return cls.bool_or_raise_validate_error(value, "a percentage is never negative", return_bool=return_bool)
        return value <= 100

Percent.is_valid(50.5)             # -> True
Percent.is_valid("50")             # -> False
Percent.validate(-5)               # -> raises: CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR — a percentage is never negative
Percent.normalize(None, process_none=True)   # -> 0
```

**Level 3 — Mutable or frozen, and mixins.**

```python
from simplibs.base import SimpleMixin
from simplibs.constant import SimpleConstant

class Doubled(SimpleMixin):
    __slots__ = ()

    def doubled(self):
        return self.value * 2

class Port(SimpleConstant):
    _type = int
    _default = 8080

frozen = Port(mutable=False)
{frozen: "web"}[frozen]            # -> 'web'
frozen.value = 80                  # -> raises: CONSTANT_VALUE_LOCKED_ERROR (AttributeError) — an immutable instance takes no write
Port(mixins=(Doubled,)).doubled()  # -> 16160
```

**Level 4 — A class from a call.**

```python
from simplibs.constant import create_constant_class

Level = create_constant_class("Level", 1, validate=lambda value: 1 <= value <= 10)
Level().value                      # -> 1
Level.is_valid(11)                 # -> False
create_constant_class("Level", None)   # -> raises: CONSTANT_CREATOR_DEFAULT_MISSING_ERROR — a constant needs a default
```

---

## 🔬 From a Declaration to a Value

```
class Age(...)  ──►  Type  ──►  Default  ──►  Rule  ──►  Call  ──►  Atom  ──►  Instance  ──►  Write
```

| Phase        | What it does                                                                          | Never does                              |
|--------------|---------------------------------------------------------------------------------------|-----------------------------------------|
| **Type**     | Turns `_type` into a class or a union (`typing.Union` too); refuses `None`, empty, nested. | Accept a type `isinstance` cannot use.  |
| **Default**  | Checks that `_default` exists, is not `None` and has the type.                        | Accept `None` as a value.               |
| **Rule**     | Checks the signature of `_validate` and runs it once with the default.                | Let a rule reject its own default.      |
| **Call**     | `base` checks the call and the mixins and asks for the profile.                      | Run again for a known combination. |
| **Atom**     | Makes the atom class of the variant (mutable or immutable), once; the default must be hashable. | Exist before the first call.            |
| **Instance** | Starts with the default, no owner, not locked, and initializes the mixins.            | Get a `__dict__` (if the class declares `__slots__ = ()`). |
| **Write**    | `value = x`: checks the lock, normalizes and plans the whole change, then stores it and logs `set`. | Store a value that did not pass, or half of a change. |

---

## 🛠️ Architecture & Package Structure

```
src/simplibs/constant/
├── SimpleConstant.py  SimpleConstantMetadata.py   ◄── the classes of the root
├── _methods/                     ◄── the logic of the five classmethods
├── metadata/                     ◄── what is checked and built from a declaration
│   ├── init_processors/
│   │   ├── type/  default/       ◄── _type and _default
│   │   └── methods/              ◄── checking a classmethod (_validate)
│   └── atom_class/               ◄── the class of the instances
├── _writing/                     ◄── the write of a value: plan, check, store
├── property_builders/            ◄── the value property
├── automate_creators/            ◄── create_constant_class
├── settings/                     ◄── the log of value changes
├── protocols/                    ◄── shapes for annotations
├── shared_api/                   ◄── for the layers built on constant
└── testing/                      ◄── the test kit for your constant classes
```

Folders that start with an underscore (`_methods/`, `_constants/`, `_validations/`, `_tools/`, `_helpers/`)
are internal. The root of the package exports the two classes, `create_constant_class` and the module
`settings`; everything else is imported from its own folder.

```python
from simplibs.constant import SimpleConstant, create_constant_class      # for constant classes
from simplibs.constant.protocols import SimpleClassLike                  # the shapes for annotations
from simplibs.constant.shared_api import process_classmethod             # for a layer above
from simplibs.constant.testing import assert_simple_constant             # for your tests
```

---

## 🏛️ The `SimpleConstant` Class — One value, one type, one rule

Derive from it and declare `_type`, `_default` and, if needed, a classmethod `_validate`. Every public
method takes the value first and has a boolean mode that never raises.

| Name                           | Description / Parameters                                                                     |
|--------------------------------|----------------------------------------------------------------------------------------------|
| `SimpleConstant`               | The core class; calling a subclass takes `mixins`, `as_atom` (ignored) and `mutable`.        |
| `_validate`                    | The rule to override: `(cls, value, *, return_bool=False)`; `False` rejects, `True` or `None` accept. |
| `validate_type`                | Checks only the type (`value`, `return_bool`).                                               |
| `validate`                     | Checks the type, then the rule (`value`, `return_bool`).                                     |
| `is_valid`                     | `validate` that never raises (`value`).                                                      |
| `normalize`                    | Returns the value to store; `None` → the default with `process_none=True` (`value`, `process_none`). |
| `bool_or_raise_validate_error` | Says no from inside `_validate`, with a reason (`value`, `problem`, `return_bool`).          |

➡️ [README_CONSTANT_SIMPLE_CONSTANT](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_SIMPLE_CONSTANT.md)

---

## 📒 `SimpleConstantMetadata` — What a constant class knows

The write-once record calculated for each constant class, read through `meta`. It implements the two hooks
of `base` and makes the atom classes on first use.

| Name                     | Description / Parameters                                                                      |
|--------------------------|-----------------------------------------------------------------------------------------------|
| `SimpleConstantMetadata` | The fields `value_type`, `value_type_name`, `default`, `validate`, `is_constant`, the hooks `build_profile(as_atom, mutable)` and `instance_base_class(profile)`, and the properties `atom_class_mutable`, `atom_class_immutable`. |

➡️ [README_CONSTANT_SIMPLE_CONSTANT_METADATA](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_SIMPLE_CONSTANT_METADATA.md)

---

## 🎯 `metadata/init_processors/type/` and `default/` — The type and the default

`_type` becomes a class or a union and its name; `_default` is checked against it. A wrong declaration ends
the `class` statement, and every card of `_type` shows the accepted forms.

| Function                       | Description / Parameters                                                        |
|--------------------------------|---------------------------------------------------------------------------------|
| `process_type`                 | `_type` → `(type, name)`; a flat tuple becomes a union (`owner_class`).         |
| `process_default_for_constant` | `_default`, which must exist, not be `None` and have the type (`default_type`, `owner_class`). |
| `exception_info_for_default`   | The class name and context of the `_default` cards (`owner_class`).             |

➡️ [README_CONSTANT_TYPE_AND_DEFAULT](https://github.com/simplibs/simplibs-constant/blob/main/docs/metadata/README_CONSTANT_TYPE_AND_DEFAULT.md)

---

## 🔍 `metadata/init_processors/methods/` — Checking a classmethod

A general checker of "a classmethod with this signature", in four steps: the method, its parameters, its
annotations and defaults, and one dry run. `constant` uses it for `_validate`; a layer above for its own
methods.

| Function                           | Description / Parameters                                                          |
|------------------------------------|-----------------------------------------------------------------------------------|
| `process_classmethod`              | Verifies a classmethod against its contract and runs it once (`method_name`, `expected_params`, … `owner_class`, `test_value`, `outcome_verifier`). |
| `verify_classmethod`               | Step 1: a callable `@classmethod`.                                                |
| `verify_params`                    | Step 2: names, order, positional count, no `*args`/`**kwargs`.                   |
| `verify_defaults`                  | Step 3: the defaults the method wrote itself (annotations are not checked).      |
| `verify_calculation`               | Step 4: the dry run and its return type.                                          |
| `validate_method_is_callable`, `validate_method_is_classmethod` | The two checks of step 1.                           |
| `exception_info_for_classmethod`, `expected_structure_for_classmethod` | The shared parts of the method cards.        |

➡️ [README_CONSTANT_CLASSMETHOD](https://github.com/simplibs/simplibs-constant/blob/main/docs/metadata/README_CONSTANT_CLASSMETHOD.md)

---

## 🧬 `metadata/atom_class/` — The class of the instances

The class between `InstanceBase` and your constant class: three slots, an `__init__` that starts from the
default, the `value` property and the two hooks of the write: `_plan_down` (mutable variant) and `_copy_values`.

| Name                       | Description / Parameters                                                       |
|----------------------------|--------------------------------------------------------------------------------|
| `make_atom_class`          | Creates the atom class of a variant, such as `AgeAtomMutableBase` (`meta`, `mutable`). |
| `create_atom_init`         | The `__init__`: default value, no owner, not locked, `init_mixins()`.          |
| `ATOM_RESERVED_NAMES`      | The names a mixin may not define on an atom.                                   |

➡️ [README_CONSTANT_ATOM_CLASS](https://github.com/simplibs/simplibs-constant/blob/main/docs/metadata/README_CONSTANT_ATOM_CLASS.md)

---

## ✍️ `_writing/` — The write of a value

Every write goes in two phases: `plan_state` checks everything (the value, the nodes above and below it, the
locks) and returns the changes; `commit_changes` then stores them and reports each one. A refused write
changes nothing. A composite of a layer above holds the value its parts give: when a value cannot be split
exactly, it reads back as the nearest one the parts can hold.

| Name             | Description / Parameters                                                                   |
|------------------|--------------------------------------------------------------------------------------------|
| `write_value`    | One value into one node; `True` when the node changed (`instance`, `value`).               |
| `write_state`    | Several writes as one, all or nothing (`pairs`, `log`, `validated`).                       |
| `plan_state`     | Checks the writes and returns the changes; stores nothing (`pairs`, `validated`).          |
| `commit_changes` | Stores the planned changes and reports them (`changes`, `log`).                            |
| `plan_down`, `copy_atom`, `rule_declared` | The hooks of an atom (`_plan_down`, `_copy_values`) and the test whether a class declares a rule. |

➡️ [README_CONSTANT_WRITING](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_WRITING.md)

---

## 🔑 `property_builders/` — The value property

The getter and the setter of `value`, for the instance itself or, with a `path`, for an inner instance of a
layer above. The setter checks the lock and hands the write to `write_value`.

| Function                   | Description / Parameters                                                  |
|----------------------------|---------------------------------------------------------------------------|
| `create_value_property`    | The property, read-only when immutable (`meta`, `mutable`, `path`).       |
| `create_value_getter`      | The getter (`meta`, `path`).                                              |
| `create_value_setter`      | The setter (`meta`, `path`).                                              |
| `raise_locked_value_error` | The card for a write to a locked instance (`value`, `instance`).          |

➡️ [README_CONSTANT_PROPERTY_BUILDERS](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_PROPERTY_BUILDERS.md)

---

## 🏭 `automate_creators/` — Constant classes from a call

`create_constant_class` writes the `class` statement for you, and the result is checked like a class
written by hand. A rule that takes the value only (a lambda, a function, a `partial`) is wrapped to the full signature.

| Function                        | Description / Parameters                                                        |
|---------------------------------|---------------------------------------------------------------------------------|
| `create_constant_class`         | A new constant class (`class_name`, `default`, `value_type`, `validate`, `module`). |
| `process_validate`              | A rule → the signature of `_validate`; the full form unchanged (`validate`, `class_name`). |
| `raise_creator_validate_not_valid` | The card for a rule that cannot be used (`validate`, `class_name`).          |
| `validate_class_name_is_str`    | The check of `class_name`.                                                      |
| `validate_constant_has_default` | The check of `default` (`class_name`, `default`).                               |
| `caller_module`                 | The module of the caller, so the created class belongs to it.                   |

➡️ [README_CONSTANT_AUTOMATE_CREATORS](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_AUTOMATE_CREATORS.md)

---

## 📣 `settings/` — The log of value changes

Every real change of a value is logged at `DEBUG` to the logger `simplibs.constant` and handed to your hook.

| Name              | Description / Parameters                                                        |
|-------------------|---------------------------------------------------------------------------------|
| `log_value_event` | Logs an event and calls the hook (`cls`, `value`, `event`).                     |
| `on_value_change` | The hook: a function `(cls, value, event)` or `None`.                           |

➡️ [README_CONSTANT_SETTINGS](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_SETTINGS.md)

---

## 🪞 `protocols/` — Shapes for annotations

Names for "shaped like a constant class, its metadata or its instance", for the type checker. They are for
annotations: the instance protocols refuse `isinstance`.

| Group            | Names                                                                                      |
|------------------|--------------------------------------------------------------------------------------------|
| `classes/`       | `SimpleConstantProtocol`, `SimpleConstantMembersProtocol`, `SimpleClassLike`, `SimpleClassType` |
| `metadata/`      | `SimpleConstantMetadataProtocol`, `SimpleMetadataLike`                                     |
| `instance/`      | `AtomInstanceProtocol`, `SimpleConstantInstanceProtocol`, `SimpleInstanceLike`, `SimpleInstanceType`, `InstanceBaseProtocol`, `SimpleInstanceBaseProtocol` |
| `methods/`       | `ClassMethodProtocol`                                                                      |
| `alias_typings/` | `ValidTypes`, `PathTuple`                                                                  |

➡️ [README_CONSTANT_PROTOCOLS](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_PROTOCOLS.md)

---

## 🧷 `shared_api/` — For the layers built on `constant`

Twenty-two parts a layer above may import, in one place, so it never reaches into the folders of this
library by their paths. Not exported from the root.

| Group                 | Names                                                                                     |
|-----------------------|-------------------------------------------------------------------------------------------|
| `metadata`            | `process_type`, `process_classmethod`, `exception_info_for_default`, `exception_info_for_classmethod`, `expected_structure_for_classmethod`, `validate_method_is_callable`, `validate_method_is_classmethod`, `validate_hashing_for_default` |
| `logic`               | `create_value_property`, `create_value_getter`, `raise_locked_value_error`                |
| `writing`             | `write_value`, `write_state`, `plan_state`, `commit_changes`                              |
| `values and settings` | `ATOM_RESERVED_NAMES`, `log_value_event`                                                  |
| `tools`               | `process_validate`, `raise_creator_validate_not_valid`, `validate_class_name_is_str`, `validate_constant_has_default`, `caller_module` |

➡️ [README_CONSTANT_SHARED_API](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_SHARED_API.md)

---

## 🧪 `testing/` — Test your own constant classes

One call runs the standard suite for your constant class; each step is a pytest subtest.

| Name                     | Description / Parameters                                                          |
|--------------------------|-----------------------------------------------------------------------------------|
| `assert_simple_constant` | The suite (`subtests`, `test_class`, `mixins`, `test_value_change`, `test_mutability`, `test_immutability`, `verbose`, `intro`, `deep_check`). |
| seven single asserts     | `assert_class_inheritance`, `assert_user_instance_creation`, `assert_instance_creation`, `assert_value_change`, `assert_mutable_behavior`, `assert_immutable_behavior`, `assert_validate_method`. |
| `TestMixin`              | A synthetic mixin that checks the machinery of mixins reaches the instance.       |

➡️ [README_CONSTANT_TESTING](https://github.com/simplibs/simplibs-constant/blob/main/docs/README_CONSTANT_TESTING.md)

---

## ⚠️ Exceptions

Every error of `constant` is a structured [`simplibs.exception`](https://pypi.org/project/simplibs-exception/)
card of one of the classes of [`simplibs-base`](https://pypi.org/project/simplibs-base/); the names start
with `CONSTANT_`. The class says **when** an error arose: `SimpleDefinitionError` when a class is written,
`SimpleInitializationError` when an instance is created, and `SimpleRuntimeError` when a value is checked or
written. The 33 errors below are 24 `SimpleDefinitionError`, 1 `SimpleInitializationError` and 8
`SimpleRuntimeError`. Each card is also an instance of the exception in *Wraps*, so `except ValueError`
catches a rejected value.

| Error name | Class | Wraps | Raised when |
|---|---|---|---|
| `CONSTANT_TYPE_NOT_DEFINED_ERROR` | `SimpleDefinitionError` | `AttributeError` | The class has no `_type`. |
| `CONSTANT_TYPE_IS_NONE_ERROR` | `SimpleDefinitionError` | `TypeError` | `_type` is `None` or `NoneType`. |
| `CONSTANT_TYPE_IS_EMPTY_ERROR` | `SimpleDefinitionError` | `ValueError` | `_type` is an empty value. |
| `CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR` | `SimpleDefinitionError` | `TypeError` | A union in `_type` contains `NoneType`. |
| `CONSTANT_TYPE_TUPLE_NESTED_ERROR` | `SimpleDefinitionError` | `TypeError` | A tuple in `_type` contains a tuple. |
| `CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR` | `SimpleDefinitionError` | `TypeError` | A tuple in `_type` contains `None` or `NoneType`. |
| `CONSTANT_TYPE_NOT_VALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `_type`, or a part of it, is not a class that `isinstance` accepts (`Any`, `list[int]`, a non-runtime `Protocol`). |
| `CONSTANT_DEFAULT_NOT_DEFINED_ERROR` | `SimpleDefinitionError` | `ValueError` | The class has no `_default`. |
| `CONSTANT_DEFAULT_IS_NONE_ERROR` | `SimpleDefinitionError` | `ValueError` | `_default` is `None`. |
| `CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR` | `SimpleDefinitionError` | `TypeError` | `_default` is not an instance of `_type`. |
| `CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR` | `SimpleDefinitionError` | `ValueError` | `_validate` rejected the default. |
| `CONSTANT_METHOD_NOT_CALLABLE_ERROR` | `SimpleDefinitionError` | `TypeError` | The method name holds something that is not callable. |
| `CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR` | `SimpleDefinitionError` | `TypeError` | The method is not decorated with `@classmethod`. |
| `CONSTANT_METHOD_PARAMS_MISMATCH_ERROR` | `SimpleDefinitionError` | `TypeError` | The parameter names or their order differ from the contract. |
| `CONSTANT_METHOD_ARGS_COUNT_ERROR` | `SimpleDefinitionError` | `TypeError` | The number of positional parameters differs. |
| `CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR` | `SimpleDefinitionError` | `TypeError` | The method has `*args` or `**kwargs`. |
| `CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR` | `SimpleDefinitionError` | `ValueError` | A positional parameter has a default the contract has not. |
| `CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR` | `SimpleDefinitionError` | `ValueError` | A positional default differs from the contract. |
| `CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR` | `SimpleDefinitionError` | `ValueError` | A keyword-only default differs from the contract. |
| `CONSTANT_METHOD_DRY_RUN_RAISED_ERROR` | `SimpleDefinitionError` | the intercepted exception | The dry run of the method raised. |
| `CONSTANT_METHOD_RETURN_TYPE_ERROR` | `SimpleDefinitionError` | `TypeError` | The dry run returned a value of another type. |
| `CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR` | `SimpleDefinitionError` | `TypeError` | `class_name` of `create_constant_class` is not a non-empty string. |
| `CONSTANT_CREATOR_DEFAULT_MISSING_ERROR` | `SimpleDefinitionError` | `ValueError` | `default` of `create_constant_class` is `None` or `UNSET`. |
| `CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR` | `SimpleDefinitionError` | `TypeError` | `validate` of `create_constant_class` is not a callable that takes one value, nor the full form. |
| `CONSTANT_META_UNHASHABLE_DEFAULT_ERROR` | `SimpleInitializationError` | `TypeError` | The default cannot be hashed (checked when the first instance needs the atom class). |
| `CONSTANT_VALUE_NOT_OF_TYPE_ERROR` | `SimpleRuntimeError` | `TypeError` | A value is not an instance of `_type`. |
| `CONSTANT_VALIDATE_REJECTED_VALUE_ERROR` | `SimpleRuntimeError` | `ValueError` | `_validate` rejected a value. |
| `CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR` | `SimpleRuntimeError` | `ValueError` | The rule rejected a value with a reason of its own. |
| `CONSTANT_VALIDATE_INVALID_RETURN_ERROR` | `SimpleRuntimeError` | `TypeError` | `_validate` returned something other than `True`, `None` or `False`. |
| `CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR` | `SimpleRuntimeError` | the intercepted exception | `_validate` raised an exception that is not a `SimpleBaseError`. |
| `CONSTANT_VALUE_IS_NONE_ERROR` | `SimpleRuntimeError` | `ValueError` | `normalize` got `None` without `process_none`. |
| `CONSTANT_VALUE_NOT_HASHABLE_ERROR` | `SimpleRuntimeError` | `TypeError` | A value to store cannot be hashed. |
| `CONSTANT_VALUE_LOCKED_ERROR` | `SimpleRuntimeError` | `AttributeError` | A write to the value of a locked or immutable instance. |

```python
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

try:
    Age.validate("42")
except TypeError as error:
    error.error_name               # -> 'CONSTANT_VALUE_NOT_OF_TYPE_ERROR'
    isinstance(error, SimpleRuntimeError)   # -> True
```

---

## 🔗 Related libraries

* **[`simplibs-base`](https://pypi.org/project/simplibs-base/)** — the engine below `constant`: the metaclass, the metadata, the mixins and the error classes.
* **[`simplibs-object`](https://pypi.org/project/simplibs-object/)** — the layer built on `constant` that makes composite objects from constants.
* **[`simplibs-mixins`](https://pypi.org/project/simplibs-mixins/)** — ready-made mixins for constants and objects.
* **[`simplibs-exception`](https://pypi.org/project/simplibs-exception/)** — the error cards; every `CONSTANT_` error is one.
* **[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/)** — `UNSET`, the value of a declaration that is missing.

---

## ☯️ About simplibs

All libraries in the **simplibs** (Simple Libraries) ecosystem share a common
engineering philosophy:

* **Dyslexia-friendly:**
We actively minimize cognitive load. Code is atomized into small, self-contained units,
files are named directly after the logical task they perform, and explanations describe
*why* something is designed, not just *what* it is.
* **Programmer's Zen:**
Nothing should be missing, and nothing should be superfluous. We value clean execution
paths and robust, understandable code architectures over rushed, messy feature sets.
* **Defensive Style:**
We actively anticipate edge cases and failure modes so that only safe operational paths
remain. Our code is built to degrade gracefully rather than crash unexpectedly.
* **Minimalism:**
Find the most direct path to the goal in as few operational steps as possible without
taking shortcuts on safety, readability, or completeness.
* **Code as Craft:**
Code should be pleasant to look at, readable at a glance, and evoke structural harmony.
We treat software engineering as a precision trade.

---

### 🤝 Contributing & Community

This is an **open-source project** built with love and care. We strongly believe in
community collaboration and welcome any feedback, bug reports, or feature ideas!

* **Want to contribute?** Feel free to open an Issue or submit a Pull Request.
* **Want to get in touch?** If you'd like to discuss the project further, collaborate,
  or just say hello, feel free to open a GitHub Issue or start a Discussion.

---

### 📝 License

This library is released under the **MIT License**. Build great things!

---
