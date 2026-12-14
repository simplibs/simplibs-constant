from typing import Any, TYPE_CHECKING
from types import UnionType
from simplibs.sentinels import UNSET
# Inners
from ._validations import (
    validate_default_is_defined,
    validate_default_is_not_none,
    validate_default_matches_annotation,
)
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


def process_default_for_constant(
    default_type: type | UnionType,
    owner_class: "SimpleClassLike",
) -> Any:
    """Read and check the `_default` of a constant class.

    Args:
        default_type: The type from `process_type`.
        owner_class: The constant class.

    Returns:
        The default value.
    """

    # 1. What the class declares
    raw_default = getattr(owner_class, "_default", UNSET)

    # 2. Only a missing, `None` or mismatching default is checked, with the cards
    if (
        raw_default is UNSET
        or raw_default is None
        or not isinstance(raw_default, default_type)
    ):
        validate_default_is_defined(raw_default, owner_class)
        validate_default_is_not_none(raw_default, owner_class)
        validate_default_matches_annotation(raw_default, default_type, owner_class)

    # 3. The default
    return raw_default


_DESIGN_NOTES = """
# process_default_for_constant — The Default of a Constant

## Purpose
A constant must have a default of its declared type. The common case, a valid default, costs one
`isinstance`. The three checks run only to produce the error. `None` is refused even where the type would take it
(`object`), because a constant never holds `None`.
"""
