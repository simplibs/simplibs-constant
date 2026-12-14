import pytest
from typing import Any, TYPE_CHECKING
from simplibs.sentinels import UNSET
from simplibs.exception.testing import maybe_subtest
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


# noinspection PyTypeChecker
def assert_validate_method(
    subtests: Any,
    test_class: "SimpleClassLike",
    *,
    verbose: bool = True,
    intro: str = "",
) -> None:
    """Assert that the target class method ``validate`` behaves correctly across valid and invalid inputs.

    Executes a multi-stage validation check on the class blueprint:
    verifies that the class default value passes validation, while the sentinels ``UNSET`` and ``None``
    consistently fail validation across both boolean mode (``return_bool=True``) and exception mode
    (``return_bool=False``). A sentinel is not checked when the type of the class accepts it
    (for example ``_type = object``).

    Args:
        subtests: The native pytest subtests fixture manager instance.
        test_class: Target class blueprint under test.
        verbose: Enables isolated pytest subtests reporting.
        intro: Optional prefix string added to the generated subtest identity name.
    """
    subintro = "test_validate_default::"

    # 1. Class default value must pass validation
    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}validate_default_pass",
        verbose=verbose,
    ):
        default = test_class.meta.default
        assert test_class.validate(default, return_bool=True), (
            f"Default value '{default!r}' failed validation for '{test_class.__name__}'."
        )

    # 2. A sentinel that the type accepts cannot be expected to fail (`_type = object` accepts both)
    unset_is_a_value = test_class.validate_type(UNSET, return_bool=True)
    none_is_a_value = test_class.validate_type(None, return_bool=True)

    # 3. `UNSET` must fail validation, in both modes
    if not unset_is_a_value:
        # 3.1 In boolean mode
        with maybe_subtest(
            subtests,
            name=f"{intro}{subintro}validate_unset_fail_bool",
            verbose=verbose,
        ):
            assert test_class.validate(UNSET, return_bool=True) is False, (
                f"validate(UNSET, return_bool=True) expected False for '{test_class.__name__}'."
            )

        # 3.2 In exception mode
        with maybe_subtest(
            subtests,
            name=f"{intro}{subintro}validate_unset_fail_exception",
            verbose=verbose,
        ):
            try:
                test_class.validate(UNSET, return_bool=False)
            except Exception:
                pass
            else:
                pytest.fail(f"validate(UNSET, return_bool=False) did not raise an exception for '{test_class.__name__}'.")

    # 4. `None` must fail validation, in both modes
    if not none_is_a_value:
        # 4.1 In boolean mode
        with maybe_subtest(
            subtests,
            name=f"{intro}{subintro}validate_none_fail_bool",
            verbose=verbose,
        ):
            assert test_class.validate(None, return_bool=True) is False, (
                f"validate(None, return_bool=True) expected False for '{test_class.__name__}'."
            )

        # 4.2 In exception mode
        with maybe_subtest(
            subtests,
            name=f"{intro}{subintro}validate_none_fail_exception",
            verbose=verbose,
        ):
            try:
                test_class.validate(None, return_bool=False)
            except Exception:
                pass
            else:
                pytest.fail(f"validate(None, return_bool=False) did not raise an exception for '{test_class.__name__}'.")


_DESIGN_NOTES = """
# assert_validate_method — Validation Engine Structural Gate

## Purpose
Verifies that the target blueprint class implements a robust validation engine (`validate`). 
It guarantees that valid default values pass validation seamlessly while invalid inputs 
(specifically `UNSET` and `None`) fail deterministically in both boolean and exception modes.

## Validation Matrix
1. **Valid Default Pass:** Asserts `test_class.validate(default, return_bool=True) == True` for 
   the class's own declared metadata default.
2. **`UNSET` Boolean Rejection:** Asserts `validate(UNSET, return_bool=True) == False`.
3. **`UNSET` Exception Rejection:** Asserts `validate(UNSET, return_bool=False)` raises a validation exception.
4. **`None` Boolean Rejection:** Asserts `validate(None, return_bool=True) == False`.
5. **`None` Exception Rejection:** Asserts `validate(None, return_bool=False)` raises a validation exception.

## A Sentinel That the Type Accepts
Steps 2 and 3 are skipped when `validate_type(UNSET)` is true, and steps 4 and 5 when `validate_type(None)`
is true. A class with `_type = object` accepts every value, so the sentinels are values for it and the
check would fail a correct class. The type is asked, not the rule: a rule that rejects a sentinel the
type accepts is not covered here.

## Pipeline Lifecycle Role
Serves as an essential method-level quality gate within orchestrators like `assert_simple_object`. 
By verifying validation mechanics prior to runtime instance mutation tests, it prevents false-positive 
passes and confirms that error handling behaves consistently across dual validation modes.
"""
