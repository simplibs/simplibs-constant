from types import SimpleNamespace

import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant._methods._validations import raise_validation_error
from simplibs.exception.testing import assert_exception_function


def one_line_rule(cls, value, *, return_bool=False):
    return value > 0


def two_line_rule(cls, value, *, return_bool=False):
    # a comment is not shown
    limit = 10

    return value < limit


NO_SOURCE_NAMESPACE: dict = {}
exec("def rule(cls, value, *, return_bool=False):\n    return value\n", NO_SOURCE_NAMESPACE)

CASES = [
    (one_line_rule, ("    return value > 0",)),
    (two_line_rule, ("    limit = 10", "    return value < limit")),
    (NO_SOURCE_NAMESPACE["rule"], ("    <source code not available>",)),
    (classmethod(one_line_rule).__get__(None, SimpleNamespace), ("    return value > 0",)),
    (print, ("    <source code not available>",)),
]


@pytest.mark.parametrize(("rule", "source_lines"), CASES, ids=["one-line", "two-lines-without-comment", "exec-without-source", "bound-classmethod", "builtin"])
def test_raise_validation_error_contract(subtests, rule, source_lines) -> None:
    cls = SimpleNamespace(__name__="Age", meta=SimpleNamespace(validate=rule))
    validate_source_list = list(source_lines)

    exc = assert_exception_function(
        subtests,
        raise_validation_error,
        invalid_params=(cls, -1),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALIDATE_REJECTED_VALUE_ERROR",
        label="value",
        expected="A value that satisfies the user-defined validation logic.",
        value=-1,
        problem="The provided value did not pass the user-defined validation rules.",
        context=f"The '_validate' method of '{cls.__name__}' returned False, indicating that the value does not meet the required validation criteria.",
        how_to_fix=(
            "Review the validation logic shown below to understand why the value was rejected:",
            *validate_source_list,
            "Ensure that the input value matches the assumptions and constraints defined in your validation method.",
            "If you intend to raise custom validation errors instead of returning False, use 'SimpleBaseError' or 'cls.bool_or_raise_validate_error()'.",
        ),
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)
