from simplibs.constant.protocols import SimpleClassLike, SimpleConstantProtocol


def test_the_name_is_another_name_of_the_constant_protocol() -> None:
    assert SimpleClassLike is SimpleConstantProtocol
