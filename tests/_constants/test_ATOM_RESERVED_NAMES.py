from simplibs.base import InstanceBase
from simplibs.constant._constants import ATOM_RESERVED_NAMES


def test_the_reserved_names_of_an_atom_are_those_of_the_instance_base_and_the_atom_members() -> None:
    assert ATOM_RESERVED_NAMES == InstanceBase.__reserved_names__ | frozenset({
        "_value",
        "value",
        "_owner",
        "owner",
        "_locked",
        "_is_mutable",
        "_root_value_setter",
        "_type",
        "_default",
        "_validate",
        "__instantiable__",
        "__reserved_names__",
        "validate_type",
        "validate",
        "is_valid",
        "normalize",
        "bool_or_raise_validate_error",
    })


def test_the_reserved_names_cannot_be_changed() -> None:
    assert type(ATOM_RESERVED_NAMES) is frozenset
