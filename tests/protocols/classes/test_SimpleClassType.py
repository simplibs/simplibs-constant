from simplibs.base.protocols import SimpleBaseProtocol
from simplibs.constant.protocols import SimpleClassType


def test_the_name_is_another_name_of_the_base_protocol() -> None:
    assert SimpleClassType is SimpleBaseProtocol
