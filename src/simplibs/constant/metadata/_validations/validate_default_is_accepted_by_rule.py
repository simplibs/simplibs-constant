from typing import Any, TYPE_CHECKING
from simplibs.base.exceptions import SimpleDefinitionError
# Outers
from ..._methods._validations._extract_clean_code_lines import _extract_clean_code_lines
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleClassLike, ClassMethodProtocol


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


_DESIGN_NOTES = """
# validate_default_is_accepted_by_rule — The Default Passes Its Own Rule

## Purpose
A constant starts with its default and `normalize` returns it without validating it again, so the
default has to be a value that its own rule accepts.

## Where It Runs
It is the `outcome_verifier` of the dry run of `_validate`, which `process_classmethod` calls with the
default as its test value. A rule that raises on the default is already reported by the dry run; this
check covers the rule that only returns `False`. `True` and `None` are accepted.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR`.

## The Signature
`process_classmethod` calls every outcome verifier with the same three arguments (the result, the class
and the method), so `bound_method` is in the signature although this check does not need it.
"""
