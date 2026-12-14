import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata.init_processors.methods.verifiers.defaults._validations import validate_kwargs_defaults
from simplibs.exception.testing import assert_exception_function

EXCEPTION_INFO = ("Price", "_validate", "Metadata validation for: Price._validate")
STRUCTURE = ("Expected structure:", "class Price(SimpleConstant):", "    ...")

def bound(func):
    return classmethod(func).__get__(None, type("Price", (), {}))


EXPECTED_KWARGS = {"return_bool": False, "limit": 3}


def make(name, value):
    def method(cls, value_):
        return True

    method.__kwdefaults__ = {name: value}
    return method


@pytest.mark.parametrize(
    "name, value, expected_value",
    [("return_bool", True, False), ("limit", 5, 3), ("extra", 1, None)],
    ids=["changed-flag", "changed-number", "unknown-name"],
)
def test_validate_kwargs_defaults_contract(subtests, name, value, expected_value) -> None:
    class_name, method_name, context = EXCEPTION_INFO
    expected_structure = STRUCTURE

    exc = assert_exception_function(
        subtests,
        validate_kwargs_defaults,
        invalid_params=(EXPECTED_KWARGS, bound(make(name, value)), EXCEPTION_INFO, STRUCTURE),
        valid_params=(EXPECTED_KWARGS, bound(make("return_bool", False)), EXCEPTION_INFO, STRUCTURE),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR",
        label=name,
        value=value,
        problem=f"Parameter '{name}' has an incorrect default value.",
        expected=repr(expected_value),
        how_to_fix=(
            f"Set the default value of '{name}' to '{expected_value}'.",
            "Or remove the default entirely; the framework will inject it automatically.",
        ) + expected_structure,
        context=context,
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)


def test_a_method_without_keyword_defaults_has_nothing_to_compare() -> None:
    def method(cls, value_):
        return True

    assert validate_kwargs_defaults(
        EXPECTED_KWARGS, bound(method), EXCEPTION_INFO, STRUCTURE,
    ) is None
