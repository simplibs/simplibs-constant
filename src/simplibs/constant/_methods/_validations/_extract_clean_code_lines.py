import inspect
import ast
import textwrap
from typing import Callable


def _extract_clean_code_lines(
    function: Callable,
) -> list[str]:
    """Return the code lines of a function body, without docstring, comments and blank lines.

    Args:
        function: The function whose source is read.

    Returns:
        The code lines, with their indentation.
    """

    # 1. The function of the user: behind a wrapper made by the creator, `__wrapped__` leads to it
    function = inspect.unwrap(function)

    # 2. A lambda has no body of its own: its source line is the whole rule
    if getattr(function, "__name__", None) == "<lambda>":
        return ["    " + inspect.getsource(function).strip()]

    # 3. Read the source (dedented: the source of a method is indented) and find the function
    source = textwrap.dedent(inspect.getsource(function))
    tree = ast.parse(source)
    func_node = next(
        node for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef)
    )

    # 4. Cut out the body
    lines = source.splitlines()
    body_start = func_node.body[0].lineno - 1
    body_end = func_node.body[-1].end_lineno
    body_lines = lines[body_start:body_end]

    # 5. Drop the docstring
    if (
        isinstance(func_node.body[0], ast.Expr)
        and isinstance(func_node.body[0].value, ast.Constant)
    ):
        docstring_end = func_node.body[0].end_lineno - func_node.body[0].lineno + 1
        body_lines = body_lines[docstring_end:]

    # 6. Keep only the code lines
    code_line_list = []
    for line in body_lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            continue
        code_line_list.append(line)
    return code_line_list


_DESIGN_NOTES = """
# _extract_clean_code_lines — The Rule as Readable Code

## Purpose
Private part of `raise_validation_error` and of the check of the default: the fix of a rejected value shows the code of the user's
`_validate`, and this strips what would only be noise there.

## Wrapped Rules and Lambdas
A rule made by the creator is a wrapper with `__wrapped__`, so the code that comes back is the code of the
user's function, not `return validate(value)`. A lambda has no body to cut out, so its source line is returned as it stands.

## Limits
`inspect.getsource` fails for functions without source (a lambda built in `exec`, a builtin). The
caller catches that and shows a placeholder.

## Methods Are Indented
The source of a method keeps its indentation, and `ast.parse` refuses an indented module, so the
source is dedented first. The lines that come back are indented as the body of a function of the
top level.
"""
