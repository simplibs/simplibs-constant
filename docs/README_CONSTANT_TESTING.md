# 🧪 `constant/testing` — Test Your Own Constant Classes

**One call runs the standard suite for your constant class: it derives from `SimpleConstant`, it can be
called, its value changes (or does not), mixins reach it, and its rule refuses `None` and `UNSET`.**

`testing/` is the test kit for the users of `constant`. `assert_simple_constant` is the entry point; the
seven single asserts it is built from are exported as well, and `TestMixin` is the synthetic mixin the deep
stage attaches. Each step runs in its own pytest subtest, so one failure does not hide the others.

```python
from simplibs.constant.testing import assert_simple_constant
```

| You want to …                                  | Use                              |
|------------------------------------------------|----------------------------------|
| test a constant class with one call            | `assert_simple_constant`         |
| test one contract only                         | one of the seven single asserts  |
| check that mixins reach the instance           | `TestMixin` (or `assert_instance_creation`) |

---

## A note on `subtests` and `verbose`

Every assert takes the `subtests` fixture of pytest first. With `verbose=True` (the default) each step runs
as `subtests.test(name)`; with `verbose=False` the steps run directly, the first failure stops the run, and
`subtests` is not used (it may be `None`). The names of the subtests start with `intro`, so a test that
checks several classes can tell them apart.
When a step fails and the next one cannot go on without it (no instance, an invalid value), the assert ends
and returns `None`, so one failure is reported once and not as a string of follow-up errors.

## A note on pytest

The kit imports `pytest` (its failures are `pytest.fail`), and `maybe_subtest` of
[`simplibs-exception`](https://pypi.org/project/simplibs-exception/). `pytest` (9.0 or newer, where the `subtests`
fixture is built in) is not a dependency of the library itself, because the root package never imports the kit.
It is the extra `testing`: `pip install simplibs-constant[testing]`. A project that tests its constants has
pytest anyway.

---

## 🧭 Table of Contents

* [`assert_simple_constant`](#assert_simple_constant)
* [The single asserts](#the-single-asserts)
* [`TestMixin`](#testmixin)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-testing--test-your-own-constant-classes)

---

### `assert_simple_constant`

Runs the standard suite for a subclass of `SimpleConstant`, in three stages.

**Parameters:**
* `subtests` (*Any*): The `subtests` fixture of pytest.
* `test_class` (*SimpleClassLike*): The constant class under test.
* `mixins` (*tuple*, keyword-only, default `UNSET`): Your own mixins for the instance of the first stage.
* `test_value_change` (*Any*, keyword-only, default `UNSET`): A valid value different from the default:
  test that the instance takes it.
* `test_mutability` (*Any*, keyword-only, default `UNSET`): A value for the mutable contract.
* `test_immutability` (*Any*, keyword-only, default `UNSET`): A value for the immutable contract.
* `verbose` (*bool*, keyword-only, default `True`): Run each step as a subtest.
* `intro` (*str*, keyword-only, default `""`): A prefix of the subtest names.
* `deep_check` (*bool*, keyword-only, default `True`): Run the third stage.

| Stage         | Asserts                                                          | Runs when                       |
|---------------|------------------------------------------------------------------|---------------------------------|
| 1. shallow    | `assert_class_inheritance`, `assert_user_instance_creation`      | always; a failed creation ends the run |
| 2. parameters | `assert_value_change`, `assert_mutable_behavior`, `assert_immutable_behavior` | each only with its test value |
| 3. deep       | `assert_instance_creation`, `assert_validate_method`             | `deep_check`; the second only when the class defines `_validate` itself |

**Returns:**
* The instance created in the first stage (after a value change it holds the new value), or `None` when
  it could not be created.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.testing import assert_simple_constant

class Age(SimpleConstant):
    _type = int
    _default = 0

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return 0 <= value <= 150

def test_age(subtests):
    assert_simple_constant(
        subtests,
        Age,
        test_value_change=42,
        test_mutability=7,
        test_immutability=9,
    )
```

<details>
<summary>🔍 Under the hood</summary>

```python
def assert_simple_constant(
    subtests: Any,
    test_class: "SimpleClassLike",
    *,
    mixins: tuple["SimpleMixinLike", ...] | UnsetType = UNSET,
    test_value_change: Any | UnsetType = UNSET,
    test_mutability: Any | UnsetType = UNSET,
    test_immutability: Any | UnsetType = UNSET,
    verbose: bool = True,
    intro: str = "",
    deep_check: bool = True,
) -> Any:
    """Run the standard test suite for a SimpleConstant subclass.

    Stages:
      1. shallow: inheritance and instantiation (with the user mixins, if any),
      2. parameter tests: value change, mutable and immutable behavior contracts,
      3. deep: synthetic TestMixin injection and `_validate` unit test (if overridden).

    Returns the instance created in the shallow stage (or None when creation failed).
    """
    # 1. SHALLOW TESTS
    assert_class_inheritance(
        subtests,
        test_class,
        verbose=verbose,
        intro=intro,
    )
    instance = assert_user_instance_creation(
        subtests,
        test_class,
        mixins=mixins,
        verbose=verbose,
        intro=intro,
    )
    if instance is None:
        return None

    # 2. PARAMETER TESTS
    if test_value_change is not UNSET:
        assert_value_change(
            subtests,
            instance,
            value=test_value_change,
            verbose=verbose,
            intro=intro,
        )

    verbose_value_change = test_value_change is UNSET
    if test_mutability is not UNSET:
        assert_mutable_behavior(
            subtests,
            test_class,
            new_value=test_mutability,
            verbose=verbose,
            verbose_value_change=verbose_value_change,
            intro=intro,
        )
    if test_immutability is not UNSET:
        assert_immutable_behavior(
            subtests,
            test_class,
            new_value=test_immutability,
            verbose=verbose,
            intro=intro,
        )

    # 3. DEEP TESTS
    if deep_check:
        assert_instance_creation(
            subtests,
            test_class,
            verbose=verbose,
            intro=intro,
        )
        if "_validate" in test_class.__dict__:
            assert_validate_method(
                subtests,
                test_class,
                verbose=verbose,
                intro=intro,
            )

    return instance
```

</details>

💡 A test value equal to the default fails the value change (the new value has to differ), so choose one
that is valid and different.

[▲ Back to top](#-table-of-contents)

---

### The single asserts

Each takes `subtests` first and the keyword arguments `verbose` and `intro`.

| Assert                          | Arguments                     | What it checks                                                      |
|---------------------------------|-------------------------------|---------------------------------------------------------------------|
| `assert_class_inheritance`      | `test_class`                  | the class is a subclass of `SimpleConstant`                         |
| `assert_user_instance_creation` | `test_class`, `mixins`        | the class can be called with your mixins (or none); returns the instance |
| `assert_instance_creation`      | `test_class`                  | an instance with `TestMixin` gets its slot, property, method, class attribute and contributed method; returns the instance |
| `assert_value_change`           | `instance`, `value`           | the value is valid, differs from the current one, and is taken by the instance you give; returns the value |
| `assert_mutable_behavior`       | `test_class`, `new_value`     | a mutable instance takes the value                                  |
| `assert_immutable_behavior`     | `test_class`, `new_value`     | an immutable instance refuses the write and keeps its value         |
| `assert_validate_method`        | `test_class`                  | the default passes; `UNSET` and `None` fail, in both modes (a sentinel that `_type` accepts, as `object` does, is not expected to fail) |

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.testing import assert_immutable_behavior, assert_validate_method

class Code(SimpleConstant):
    _type = str
    _default = "A"

def test_code_is_frozen(subtests):
    assert_immutable_behavior(subtests, Code, new_value="B")
    assert_validate_method(subtests, Code)
```

[▲ Back to top](#-table-of-contents)

---

### `TestMixin`

A synthetic mixin that checks the machinery of mixins reaches the instance. It has no compatibility
restriction, so it fits every constant.

| It contributes          | Name                   | Value                                |
|-------------------------|------------------------|--------------------------------------|
| a slot                  | `_test_slot`           | `"test_value"`, set by `init_mixins` |
| a property with a setter | `test_property`       | the slot                             |
| a method                | `test_method()`        | `"[TestMixin] property=test_value"`  |
| a class attribute       | `test_class_attribute` | `"class_level_ok"`, via `contribute` |
| a method (delivered by `contribute`) | `test_contributed_method()` | `"contributed_method_ok"` |

`__test__ = False` keeps pytest from collecting it as a test class.

**Example usage:**
```python
from simplibs.constant import SimpleConstant
from simplibs.constant.testing import TestMixin

class Age(SimpleConstant):
    _type = int
    _default = 0

age = Age(mixins=(TestMixin,))
age.test_property                  # -> 'test_value'
age.test_method()                  # -> '[TestMixin] property=test_value'
age.test_class_attribute           # -> 'class_level_ok'
age.test_contributed_method()      # -> 'contributed_method_ok'
age.value                          # -> 0
```

<details>
<summary>🔍 Under the hood</summary>

```python
class TestMixin(SimpleMixin):
    """Synthetic mixin used to verify that mixin machinery reaches the runtime instance.

    It contributes one slot, one property, one method (all declared in the mixin itself),
    plus one class attribute and one more method delivered through `contribute`. The method from
    `contribute` is an ordinary instance method; it only reaches the class by another way.
    """
    __test__ = False  # Prevents pytest from discovering this class as a test suite

    # Compatibility flags (unrestricted for test flexibility)
    _constant_only = False
    _composite_only = False
    _mutable_only = False
    _immutable_only = False

    # Slots
    __slots__ = ()
    _state_slots = ("_test_slot",)

    def init_mixins(self) -> None:
        """Set the test slot."""
        self._test_slot = "test_value"

    @property
    def test_property(self) -> str:
        """The value of the test slot."""
        return self._test_slot

    @test_property.setter
    def test_property(self, value: str) -> None:
        """Set the test slot."""
        self._test_slot = value

    def test_method(self) -> str:
        """Show the value of the test slot."""
        return f"[TestMixin] property={self._test_slot}"

    @staticmethod
    def contribute(blueprint, profile) -> dict:
        """Contribute one class attribute and one method."""
        def test_contributed_method(self) -> str:
            return "contributed_method_ok"

        return {
            "test_class_attribute": "class_level_ok",
            "test_contributed_method": test_contributed_method,
        }
```

</details>

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

It raises no cards of its own: a failed check is a pytest failure (`assert` or `pytest.fail`).

[⬅️ Back to main README](../README.md#-testing--test-your-own-constant-classes)
