from simplibs.constant import SimpleConstant
from simplibs.constant.protocols import SimpleConstantMetadataProtocol


class Age(SimpleConstant):
    _type = int
    _default = 5


def test_the_metadata_of_a_constant_has_the_shape_of_the_protocol() -> None:
    assert isinstance(Age.meta, SimpleConstantMetadataProtocol)


def test_a_plain_object_does_not_have_the_shape() -> None:
    assert not isinstance(object(), SimpleConstantMetadataProtocol)
