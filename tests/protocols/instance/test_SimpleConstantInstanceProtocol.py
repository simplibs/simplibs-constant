from simplibs.base.protocols import SimpleInstanceBaseProtocol
from simplibs.constant.protocols import AtomInstanceProtocol, SimpleConstantInstanceProtocol


def test_it_is_an_atom_with_the_base_markers() -> None:
    assert AtomInstanceProtocol in SimpleConstantInstanceProtocol.__mro__
    assert SimpleInstanceBaseProtocol in SimpleConstantInstanceProtocol.__mro__


def test_it_is_a_protocol_for_annotations() -> None:
    assert getattr(SimpleConstantInstanceProtocol, "_is_protocol", False) is True


def test_isinstance_is_refused_because_the_protocol_is_for_typing_only() -> None:
    import pytest
    from simplibs.constant import SimpleConstant

    class Age(SimpleConstant):
        __slots__ = ()
        _type = int
        _default = 5

    with pytest.raises(TypeError):
        isinstance(Age(), SimpleConstantInstanceProtocol)
