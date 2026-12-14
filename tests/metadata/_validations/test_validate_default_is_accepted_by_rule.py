import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.constant.metadata._validations import validate_default_is_accepted_by_rule
from simplibs.exception.testing import assert_exception_function


@pytest.mark.parametrize("default", [5, "x", -1], ids=["int", "text", "negative"])
def test_validate_default_is_accepted_by_rule_contract(subtests, default) -> None:
    owner = type("Price", (), {"_default": default})
    class_name = owner.__name__
    default_value = default

    exc = assert_exception_function(
        subtests,
        validate_default_is_accepted_by_rule,
        invalid_params=(False, owner, print),
        valid_params=(True, owner, print),
        exception_type=SimpleDefinitionError,
        error_name="CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR",
        label="_default",
        value=default_value,
        expected="A default value that the rule '_validate' accepts.",
        problem=f"The rule '_validate' of '{class_name}' returned False for its own default {default_value!r}.",
        context=f"Metadata validation for: {class_name}._validate",
        how_to_fix=(
            "Change '_default' to a value that '_validate' accepts.",
            "Or change '_validate' so that it accepts the default.",
            "A constant starts with its default, so the default has to be a valid value.",
        ),
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)


@pytest.mark.parametrize("calculated", [True, None, 0, "", [], 1], ids=["true", "none", "zero", "empty-text", "empty-list", "one"])
def test_only_the_value_false_itself_counts_as_a_rejection(calculated) -> None:
    owner = type("Price", (), {"_default": 5})

    assert validate_default_is_accepted_by_rule(calculated, owner, print) is None
