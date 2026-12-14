from typing import Any, TYPE_CHECKING
from simplibs.exception.testing import maybe_subtest
# Outers
from .... import SimpleConstant
# Annotations
if TYPE_CHECKING:
    from ....protocols import SimpleClassLike


# noinspection PyTypeChecker
def assert_class_inheritance(
    subtests: Any,
    test_class: "SimpleClassLike",
    *,
    verbose: bool = True,
    intro: str = "",
) -> None:
    """Verify that the tested class derives from SimpleConstant."""
    subintro = "test_class_inheritance::"

    with maybe_subtest(
        subtests,
        name=f"{intro}{subintro}test_inheritance_simple_constant",
        verbose=verbose,
    ):
        assert isinstance(test_class, type) and issubclass(test_class, SimpleConstant), (
            f"Expected {test_class!r} to be a class derived from SimpleConstant."
        )


_DESIGN_NOTES = """
# assert_class_inheritance — The Class Is a Constant

## Purpose
The first shallow check of the suite: the tested object is a class derived from `SimpleConstant`.

"""
