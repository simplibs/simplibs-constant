# 📒 `SimpleConstantMetadata` — What a Constant Class Knows

**The record calculated once for each constant class: its type, its default, its rule, and the two
classes its instances are built on.**

`SimpleConstantMetadata` derives from `SimpleBaseMetadata` of
[`simplibs-base`](https://pypi.org/project/simplibs-base/). It adds the fields of a constant and implements
the two hooks a layer has to give `base`: `build_profile` (the facts about an instance) and
`instance_base_class` (the class an instance stands on). Every field is write-once, as in `base`, and is
read through `meta` of the class.

```python
from simplibs.constant import SimpleConstantMetadata
```

---

## A note on when the work is done

| When                          | What happens                                                                    |
|-------------------------------|---------------------------------------------------------------------------------|
| the `class` statement runs    | `_process_user_data`: `_type`, `_default` and `_validate` are read and checked  |
| the class is called           | `build_profile`, then `instance_base_class`                                     |
| the first call of each variant | the atom class of that variant (mutable or immutable) is made and kept; the default has to be hashable |

A wrong declaration therefore fails where it is written, and a class that is never called makes no atom
class. The making is guarded by a lock (and checked again inside it), so two threads that call the class for
the first time together get one atom class, not two.

## A note on the hash of the default

Every instance starts with the default of the class: **the same object**, not a copy. A mutable default (a
`list`) would be shared by all instances and by the class, so a change in place through one of them would
show in all of them. A value that can be hashed is, in practice, one that cannot be changed in place, so
every value an instance stores has to be hashable, and so has the **default**. It is checked once, when the atom class of a variant is first made: a constant of
`_type = list` can be declared, but the first `Tags()` or `Tags(mutable=False)` raises
`CONSTANT_META_UNHASHABLE_DEFAULT_ERROR`. A value assigned later that cannot be hashed raises
`CONSTANT_VALUE_NOT_HASHABLE_ERROR` ([atom class](metadata/README_CONSTANT_ATOM_CLASS.md)).

---

## 🧭 Table of Contents

* [`SimpleConstantMetadata`](#simpleconstantmetadata)
* [`_process_user_data`](#_process_user_data)
* [`build_profile`](#build_profile)
* [`instance_base_class`](#instance_base_class)
* [`atom_class_mutable` and `atom_class_immutable`](#atom_class_mutable-and-atom_class_immutable)
* [`validate_default_is_accepted_by_rule`](#validate_default_is_accepted_by_rule)
* [`validate_hashing_for_default`](#validate_hashing_for_default)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-simpleconstantmetadata--what-a-constant-class-knows)

---

### `SimpleConstantMetadata`

The metadata of one constant class. It is created by the metaclass of `base` when the class is written;
you read it, you do not create it.

**Fields** (besides the eight of `SimpleBaseMetadata`, such as `class_name`, `name_snake`,
`blueprint_path`):

| Field                   | Type            | Description                                                       |
|-------------------------|-----------------|-------------------------------------------------------------------|
| `value_type`            | `ValidTypes`    | The type from `_type`: a class or a union.                        |
| `value_type_name`       | `str`           | The type as text, for messages (`'int'`, `'int \| str'`).         |
| `default`               | `Any`           | The default value.                                                |
| `validate`              | bound method    | The verified `_validate`, bound to the class.                     |
| `is_constant`           | `bool`          | Always `True`.                                                    |
| `_atom_class_mutable`   | class or `UNSET` | The cached atom class of mutable instances.                      |
| `_atom_class_immutable` | class or `UNSET` | The cached atom class of immutable instances.                    |

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

Age.meta.value_type                # -> <class 'int'>
Age.meta.value_type_name           # -> 'int'
Age.meta.default                   # -> 0
Age.meta.is_constant               # -> True
Age.meta.name_snake                # -> 'age'
Age.meta.default = 5               # -> raises: BASE_META_FIELD_ALREADY_SET_ERROR — a field is written once
```

<details>
<summary>🔍 Under the hood</summary>

```python
class SimpleConstantMetadata(SimpleBaseMetadata):
    """The metadata of a constant class: its type, default, rule and the two atom classes.

    Extends the base metadata. The atom classes are made on first use and then kept.
    """

    __slots__ = (
        "value_type",
        "default",
        "validate",
        "value_type_name",
        "is_constant",
        "_atom_class_mutable",
        "_atom_class_immutable",
    )

    def _process_user_data(self: "SimpleConstantMetadataProtocol") -> None:
        """Read and check `_type`, `_default` and `_validate` of the class."""

        # 1. A constant is always atomic
        self.is_constant = True

        # 2. The type of the value, and its name for messages
        self.value_type, self.value_type_name = process_type(
            owner_class=self.owner_class
        )

        # 3. The default value
        self.default = process_default_for_constant(
            default_type=self.value_type,
            owner_class=self.owner_class,
        )

        # 4. The rule `_validate`, verified against its contract; it has to accept the default
        self.validate = process_classmethod(
            method_name="_validate",
            expected_params=("cls", "value", "return_bool"),
            expected_args_params_count=2,
            expected_args_defaults=(),
            expected_kwargs_defaults={"return_bool": False},
            expected_return_type=bool | None,
            test_value=(self.default,),
            test_kwargs={"return_bool": True},
            return_hint=VALIDATE_RETURN_HINT,
            owner_class=self.owner_class,
            outcome_verifier=validate_default_is_accepted_by_rule,
        )

        # 5. The atom classes are made on first use
        self._atom_class_mutable = UNSET
        self._atom_class_immutable = UNSET

    def build_profile(
        self: "SimpleConstantMetadataProtocol",
        as_atom: bool,
        mutable: bool,
    ) -> InstanceProfile:
        """Build the profile of an instance of this constant.

        Args:
            as_atom: Ignored; a constant is always an atom.
            mutable: The instance may change.

        Returns:
            The profile of an atom.
        """

        # 1. The profile
        return InstanceProfile(
            is_atom=True,
            mutable=mutable,
            default=self.default,
            names_unique=True,
        )

    def instance_base_class(
        self: "SimpleConstantMetadataProtocol",
        profile: InstanceProfile,
    ) -> "AtomInstanceProtocol":
        """Choose the atom class by the mutability of the profile."""
        return self.atom_class_mutable if profile.mutable else self.atom_class_immutable

    @property
    def atom_class_mutable(self: "SimpleConstantMetadataProtocol") -> "AtomInstanceProtocol":
        """The atom class of mutable instances; made on first use."""

        # 1. Already made: no lock
        atom_class = self._atom_class_mutable
        if atom_class is UNSET:
            # 2. Made once, even when two threads arrive together
            with _ATOM_CLASS_LOCK:
                atom_class = self._atom_class_mutable
                if atom_class is UNSET:
                    validate_hashing_for_default(self)
                    atom_class = self._atom_class_mutable = make_atom_class(
                        self.owner_class.__metadata__
                    )
        return atom_class

    @property
    def atom_class_immutable(self: "SimpleConstantMetadataProtocol") -> "AtomInstanceProtocol":
        """The atom class of immutable instances; made on first use."""

        # 1. Already made: no lock
        atom_class = self._atom_class_immutable
        if atom_class is UNSET:
            # 2. Made once, even when two threads arrive together
            with _ATOM_CLASS_LOCK:
                atom_class = self._atom_class_immutable
                if atom_class is UNSET:
                    validate_hashing_for_default(self)
                    atom_class = self._atom_class_immutable = make_atom_class(
                        self.owner_class.__metadata__,
                        mutable=False,
                    )
        return atom_class
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `_process_user_data`

The hook of `SimpleBaseMetadata` that reads the declaration of the user. It runs once, when the class is
written, and fills the fields in this order:

| Step | Field                              | Done by                                                          |
|------|------------------------------------|------------------------------------------------------------------|
| 1    | `is_constant`                      | `True`                                                           |
| 2    | `value_type`, `value_type_name`    | [`process_type`](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#process_type) |
| 3    | `default`                          | [`process_default_for_constant`](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#process_default_for_constant) |
| 4    | `validate`                         | [`process_classmethod`](metadata/README_CONSTANT_CLASSMETHOD.md#process_classmethod), with the default as the test value and `validate_default_is_accepted_by_rule` as the check of the result |
| 5    | `_atom_class_mutable`, `_atom_class_immutable` | `UNSET`, until the first call                        |

**Raises:**
* `SimpleDefinitionError`: the errors of the three steps; see their pages and
  [`validate_default_is_accepted_by_rule`](#validate_default_is_accepted_by_rule).

<details>
<summary>🔍 Under the hood</summary>

```python
def _process_user_data(self: "SimpleConstantMetadataProtocol") -> None:
    """Read and check `_type`, `_default` and `_validate` of the class."""

    # 1. A constant is always atomic
    self.is_constant = True

    # 2. The type of the value, and its name for messages
    self.value_type, self.value_type_name = process_type(
        owner_class=self.owner_class
    )

    # 3. The default value
    self.default = process_default_for_constant(
        default_type=self.value_type,
        owner_class=self.owner_class,
    )

    # 4. The rule `_validate`, verified against its contract; it has to accept the default
    self.validate = process_classmethod(
        method_name="_validate",
        expected_params=("cls", "value", "return_bool"),
        expected_args_params_count=2,
        expected_args_defaults=(),
        expected_kwargs_defaults={"return_bool": False},
        expected_return_type=bool | None,
        test_value=(self.default,),
        test_kwargs={"return_bool": True},
        return_hint=VALIDATE_RETURN_HINT,
        owner_class=self.owner_class,
        outcome_verifier=validate_default_is_accepted_by_rule,
    )

    # 5. The atom classes are made on first use
    self._atom_class_mutable = UNSET
    self._atom_class_immutable = UNSET
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `build_profile`

The hook of `base` that gives the facts about an instance before it is built.

**Parameters:**
* `as_atom` (*bool*): Ignored; a constant is always an atom.
* `mutable` (*bool*): The instance may change its value.

**Returns:**
* `InstanceProfile`: `is_atom=True`, the given `mutable`, the `default` of the class and
  `names_unique=True` (a constant is one node).

**Raises:**
* Nothing: the default is not checked here but when the atom class is made (see the note on the hash).

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Tags(SimpleConstant):
    _type = list
    _default = []

Tags.meta.build_profile(True, True).is_atom        # -> True
Tags()                                             # -> raises: CONSTANT_META_UNHASHABLE_DEFAULT_ERROR — a list cannot be hashed
Tags(mutable=False)                                # -> raises: CONSTANT_META_UNHASHABLE_DEFAULT_ERROR
```

<details>
<summary>🔍 Under the hood</summary>

```python
def build_profile(
    self: "SimpleConstantMetadataProtocol",
    as_atom: bool,
    mutable: bool,
) -> InstanceProfile:
    """Build the profile of an instance of this constant.

    Args:
        as_atom: Ignored; a constant is always an atom.
        mutable: The instance may change.

    Returns:
        The profile of an atom.
    """

    # 1. The profile
    return InstanceProfile(
        is_atom=True,
        mutable=mutable,
        default=self.default,
        names_unique=True,
    )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `instance_base_class`

The hook of `base` that chooses the class an instance stands on: the mutable or the immutable
[atom class](metadata/README_CONSTANT_ATOM_CLASS.md), by the profile.

**Parameters:**
* `profile` (*InstanceProfile*): The profile from `build_profile`.

**Returns:**
* The atom class: `atom_class_mutable` or `atom_class_immutable`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

profile = Age.meta.build_profile(True, False)
Age.meta.instance_base_class(profile).__name__     # -> 'AgeAtomImmutableBase'
```

**Under the hood:**
```python
def instance_base_class(
    self: "SimpleConstantMetadataProtocol",
    profile: InstanceProfile,
) -> "AtomInstanceProtocol":
    """Choose the atom class by the mutability of the profile."""
    return self.atom_class_mutable if profile.mutable else self.atom_class_immutable
```

[▲ Back to top](#-table-of-contents)

---

### `atom_class_mutable` and `atom_class_immutable`

Two read-only properties: the atom class of each variant, made by
[`make_atom_class`](metadata/README_CONSTANT_ATOM_CLASS.md#make_atom_class) on first use and then kept.

The first making checks that the default can be hashed ([`validate_hashing_for_default`](#validate_hashing_for_default)).

| Property               | Returns                          |
|------------------------|----------------------------------|
| `atom_class_mutable`   | `<ClassName>AtomMutableBase`     |
| `atom_class_immutable` | `<ClassName>AtomImmutableBase`   |

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Age(SimpleConstant):
    _type = int
    _default = 0

Age.meta.atom_class_mutable.__name__                          # -> 'AgeAtomMutableBase'
Age.meta.atom_class_mutable is Age.meta.atom_class_mutable    # -> True
```

**Under the hood:**
```python
@property
def atom_class_mutable(self: "SimpleConstantMetadataProtocol") -> "AtomInstanceProtocol":
    """The atom class of mutable instances; made on first use."""

    # 1. Already made: no lock
    atom_class = self._atom_class_mutable
    if atom_class is UNSET:
        # 2. Made once, even when two threads arrive together
        with _ATOM_CLASS_LOCK:
            atom_class = self._atom_class_mutable
            if atom_class is UNSET:
                validate_hashing_for_default(self)
                atom_class = self._atom_class_mutable = make_atom_class(
                    self.owner_class.__metadata__
                )
    return atom_class
```

[▲ Back to top](#-table-of-contents)

---

### `validate_default_is_accepted_by_rule`

The check of the result of the dry run of `_validate`: a rule that returns `False` for its own default ends
the definition. A constant starts with its default, and `normalize` returns the default without validating
it again, so the default has to be a value the rule accepts. A rule that **raises** on the default is
reported by the dry run itself (`CONSTANT_METHOD_DRY_RUN_RAISED_ERROR`).

**Parameters:**
* `calculated_value` (*Any*): What `_validate` returned for the default.
* `owner_class` (*SimpleClassLike*): The class that is being written.
* `bound_method` (*ClassMethodProtocol*): The method; not used, but every outcome verifier receives it.

**Raises:**
* `SimpleDefinitionError` (`CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR`, also a `ValueError`): The
  result is `False`.

**Example usage:**
```python
from simplibs.constant import SimpleConstant

class Positive(SimpleConstant):
    _type = int
    _default = 1

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value > 0

class Zero(Positive):
    _default = 0                   # -> raises: CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR — the inherited rule rejects 0
```

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_default_is_accepted_by_rule(
    calculated_value: Any,
    owner_class: "SimpleClassLike",
    bound_method: "ClassMethodProtocol",
) -> None:
    """Check that the rule `_validate` does not reject the default of its own class.

    Args:
        calculated_value: What `_validate` returned for the default in the dry run.
        owner_class: The constant class that is being defined.
        bound_method: The method `_validate`, bound to the class.
    """

    # 1. Only a rejection reaches the card
    if calculated_value is False:
        # 1.1 The facts for the message
        class_name = owner_class.__name__
        default_value = owner_class._default

        # 1.1.1 The code of the rule, so the author sees why it said no
        try:
            rule_source = _extract_clean_code_lines(getattr(bound_method, "__func__", bound_method))
        except Exception:
            rule_source = ["    <source code not available>"]

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR",
            label="_default",
            value=default_value,
            expected="A default value that the rule '_validate' accepts.",
            problem=f"The rule '_validate' of '{class_name}' returned False for its own default {default_value!r}.",
            context=f"Metadata validation for: {class_name}._validate",
            how_to_fix=(
                "The rule '_validate' as it is written:",
                *rule_source,
                "Change '_default' to a value that '_validate' accepts.",
                "Or change '_validate' so that it accepts the default.",
                "A constant starts with its default, so the default has to be a valid value.",
            ),
            exception=ValueError,
        )
```

</details>

[▲ Back to top](#-table-of-contents)

---

### `validate_hashing_for_default`

The check that `hash(meta.default)` succeeds, run when the atom class of a variant is first made. The card
is raised `from` the original exception. The class itself may declare such a type and default; only its
instances need a hashable one.

**Parameters:**
* `meta` (*SimpleMetadataLike*): The metadata of the constant class.

**Raises:**
* `SimpleInitializationError` (`CONSTANT_META_UNHASHABLE_DEFAULT_ERROR`, also a `TypeError`): The default
  cannot be hashed.

<details>
<summary>🔍 Under the hood</summary>

```python
def validate_hashing_for_default(
    meta: "SimpleMetadataLike",
) -> None:
    """Check that the default value can be hashed.

    Args:
        meta: The metadata of the constant class.
    """

    # 1. Try to hash the default
    try:
        hash(meta.default)
    except Exception as error:
        # 2. Not hashable: the card
        raise SimpleInitializationError(
            error_name="CONSTANT_META_UNHASHABLE_DEFAULT_ERROR",
            label="_default",
            expected="A hashable default value.",
            value=meta.default,
            problem=(
                f"An instance of '{meta.class_name}' cannot start with a "
                f"non-hashable default value."
            ),
            context=f"First instance of the constant class '{meta.class_name}'.",
            how_to_fix=(
                "Ensure that the default value is hashable.",
                "A value that cannot be hashed is a mutable one: every instance would receive the same object, "
                "so a change made through one instance would show in all the others and in the class.",
                "Examples of hashable values: int, float, str, tuple, frozenset.",
                "Examples of non-hashable values: list, dict, set, custom mutable objects.",
                "The class itself may declare such a type and default; only its instances need a hashable one.",
            ),
            exception=TypeError,
        ) from error
```

</details>

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

The two checks live in the private folder `metadata/_validations/` and are run by the metadata.

| Error name                                    | Class                       | Wraps        | Raised by                                            | When                                                        |
|-----------------------------------------------|-----------------------------|--------------|------------------------------------------------------|-------------------------------------------------------------|
| `CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR` | `SimpleDefinitionError`     | `ValueError` | `_process_user_data` (`validate_default_is_accepted_by_rule`) | `_validate` returned `False` for the default of its class. |
| `CONSTANT_META_UNHASHABLE_DEFAULT_ERROR`      | `SimpleInitializationError` | `TypeError`  | `atom_class_mutable`, `atom_class_immutable` (`validate_hashing_for_default`) | The atom class of a variant is first made and the default cannot be hashed. |

[⬅️ Back to main README](../README.md#-simpleconstantmetadata--what-a-constant-class-knows)
