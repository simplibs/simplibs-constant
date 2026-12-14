VALIDATE_RETURN_HINT = "Return 'True' or 'None' to accept the value, 'False' to reject it."
"""The line of the fix about what `_validate` may return; shared by the dry run and the run."""


_DESIGN_NOTES = """
# VALIDATE_RETURN_HINT — What `_validate` May Return

## Purpose
The same sentence is shown when the dry run of `_validate` gives a result of a wrong type and when a
later run does. One constant keeps them from drifting apart.
"""
