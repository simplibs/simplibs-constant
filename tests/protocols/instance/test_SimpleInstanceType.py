from simplibs.constant.protocols import SimpleConstantInstanceProtocol, SimpleInstanceType


def test_the_name_is_another_name_of_the_constant_instance_protocol() -> None:
    assert SimpleInstanceType is SimpleConstantInstanceProtocol
