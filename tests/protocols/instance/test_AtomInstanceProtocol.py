import inspect

from simplibs.constant import SimpleConstant
from simplibs.constant.protocols import AtomInstanceProtocol


class Age(SimpleConstant):
    __slots__ = ()
    _type = int
    _default = 5


MEMBERS = ("_value", "_owner", "_locked", "value", "owner")


def parameters(function) -> list[tuple[str, object]]:
    signature = inspect.signature(function)
    return [(name, parameter.default) for name, parameter in signature.parameters.items() if name != "self"]


def test_a_mutable_instance_has_every_member_of_the_protocol() -> None:
    instance = Age(mutable=True)

    for name in MEMBERS + ("_root_value_setter",):
        assert hasattr(instance, name), name
        assert name in dir(AtomInstanceProtocol) or name in AtomInstanceProtocol.__annotations__, name


def test_the_setter_of_the_protocol_has_the_parameters_of_the_real_one() -> None:
    real = Age(mutable=True)._root_value_setter
    declared = AtomInstanceProtocol._root_value_setter

    assert parameters(declared) == parameters(real) == [("value", inspect.Parameter.empty), ("recalculate_up", True)]


def test_the_setter_of_the_protocol_tells_whether_the_value_changed() -> None:
    real = Age(mutable=True)._root_value_setter

    assert inspect.signature(AtomInstanceProtocol._root_value_setter).return_annotation is bool
    assert inspect.signature(real).return_annotation in (bool, "bool")


def test_an_immutable_instance_has_no_setter_and_says_so_by_its_flag() -> None:
    instance = Age(mutable=False)

    assert not hasattr(instance, "_root_value_setter")
    assert instance._is_mutable is False
    assert Age(mutable=True)._is_mutable is True


def test_isinstance_is_refused_because_the_protocol_is_for_typing_only() -> None:
    import pytest

    with pytest.raises(TypeError):
        isinstance(Age(), AtomInstanceProtocol)
