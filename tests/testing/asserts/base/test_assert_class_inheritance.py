import pytest
from types import SimpleNamespace

from simplibs.base import SimpleMixin
from simplibs.constant import SimpleConstant

FAILS = (AssertionError, pytest.fail.Exception)


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0
from simplibs.constant.testing import assert_class_inheritance


def test_a_class_derived_from_the_constant_passes(subtests) -> None:
    assert assert_class_inheritance(subtests, Age, verbose=False) is None


@pytest.mark.parametrize("candidate", [int, object, 5, "Age", SimpleMixin, None], ids=["int", "object", "number", "text", "mixin", "none"])
def test_anything_else_is_refused(subtests, candidate) -> None:
    with pytest.raises(AssertionError):
        assert_class_inheritance(subtests, candidate, verbose=False)
