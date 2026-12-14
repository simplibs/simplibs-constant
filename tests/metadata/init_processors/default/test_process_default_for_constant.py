import pytest
from simplibs.base.exceptions import SimpleDefinitionError
from simplibs.sentinels import UNSET
from simplibs.constant.metadata.init_processors.default import process_default_for_constant


def owner_with(default):
    return type("Price", (), {} if default is UNSET else {"_default": default})


@pytest.mark.parametrize(
    ("default_type", "default"),
    [(int, 5), (int, 0), (str, ""), (str | bytes, b"x"), (int | str, "x"), (list, []), (int, False)],
    ids=["int", "zero", "empty-text", "union-bytes", "union-text", "empty-list", "bool-is-an-int"],
)
def test_a_default_of_the_declared_type_is_returned_unchanged(default_type, default) -> None:
    assert process_default_for_constant(default_type, owner_with(default)) is default


@pytest.mark.parametrize(
    ("default_type", "default", "error_name"),
    [
        (int, UNSET, "CONSTANT_DEFAULT_NOT_DEFINED_ERROR"),
        (int, None, "CONSTANT_DEFAULT_IS_NONE_ERROR"),
        (int, "text", "CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR"),
        (int, 1.5, "CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR"),
        (str | bytes, 5, "CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR"),
    ],
    ids=["missing", "none", "text-for-int", "float-for-int", "number-for-union"],
)
def test_a_default_that_breaks_a_rule_is_refused_with_the_error_of_that_rule(default_type, default, error_name) -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        process_default_for_constant(default_type, owner_with(default))

    assert caught.value.error_name == error_name
    assert caught.value.label == "_default"


def test_the_default_of_a_parent_class_is_inherited() -> None:
    parent = type("Parent", (), {"_default": 3})
    child = type("Child", (parent,), {})

    assert process_default_for_constant(int, child) == 3
