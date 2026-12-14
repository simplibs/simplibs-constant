from simplibs.constant import SimpleConstant
from simplibs.constant.protocols import ClassMethodProtocol


class Age(SimpleConstant):
    _type = int
    _default = 5


def plain_function(value):
    return value


def test_a_bound_classmethod_has_the_shape_of_the_protocol() -> None:
    assert isinstance(Age.validate, ClassMethodProtocol)


def test_a_plain_function_does_not_have_the_shape() -> None:
    assert not isinstance(plain_function, ClassMethodProtocol)
    assert not isinstance(5, ClassMethodProtocol)
