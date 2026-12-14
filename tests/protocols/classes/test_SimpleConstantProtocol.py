from simplibs.constant import SimpleConstant
from simplibs.constant.protocols import SimpleConstantProtocol


class Age(SimpleConstant):
    _type = int
    _default = 5


def test_a_declared_constant_has_the_shape_of_the_protocol() -> None:
    assert isinstance(Age, SimpleConstantProtocol)
    assert isinstance(SimpleConstant, SimpleConstantProtocol)


def test_a_plain_class_does_not_have_the_shape() -> None:
    assert not isinstance(int, SimpleConstantProtocol)
    assert not isinstance(object(), SimpleConstantProtocol)
