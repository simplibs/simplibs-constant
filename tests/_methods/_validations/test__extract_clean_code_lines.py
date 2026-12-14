from simplibs.constant._methods._validations._extract_clean_code_lines import _extract_clean_code_lines


def only_code(value):
    result = value + 1
    return result


def with_docstring(value):
    """A short docstring."""
    return value


def with_long_docstring(value):
    """A long docstring.

    It has many lines.
    """
    return value


def with_comments_and_blank_lines(value):
    # first comment

    total = value  # a trailing comment stays with its line

    # second comment
    return total


def with_nested_block(value):
    if value:
        for item in value:
            print(item)
    return value


def with_only_a_docstring():
    """Nothing else."""


@staticmethod
def decorated(value):
    return value


def test_the_lines_of_the_body_are_returned_with_their_indentation() -> None:
    assert _extract_clean_code_lines(only_code) == ["    result = value + 1", "    return result"]


def test_a_docstring_is_left_out() -> None:
    assert _extract_clean_code_lines(with_docstring) == ["    return value"]


def test_a_docstring_of_several_lines_is_left_out() -> None:
    assert _extract_clean_code_lines(with_long_docstring) == ["    return value"]


def test_blank_lines_and_comment_lines_are_left_out() -> None:
    assert _extract_clean_code_lines(with_comments_and_blank_lines) == [
        "    total = value  # a trailing comment stays with its line",
        "    return total",
    ]


def test_the_relative_indentation_of_nested_blocks_is_kept() -> None:
    assert _extract_clean_code_lines(with_nested_block) == [
        "    if value:",
        "        for item in value:",
        "            print(item)",
        "    return value",
    ]


def test_a_function_with_only_a_docstring_has_no_code_lines() -> None:
    assert _extract_clean_code_lines(with_only_a_docstring) == []


def test_the_decorator_line_is_not_part_of_the_body() -> None:
    assert _extract_clean_code_lines(decorated.__func__) == ["    return value"]


def test_a_function_defined_inside_another_function_is_dedented() -> None:
    def inner(value):
        return value * 2

    assert _extract_clean_code_lines(inner) == ["    return value * 2"]


def test_a_lambda_gives_its_own_source_line_as_the_whole_rule() -> None:
    rule = lambda value: value > 0

    assert _extract_clean_code_lines(rule) == ["    rule = lambda value: value > 0"]
