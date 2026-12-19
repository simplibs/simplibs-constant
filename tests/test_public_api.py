import importlib
from pathlib import Path

import pytest

PACKAGE_NAME = "constant"  # the part after `simplibs.`, filled in by the generator

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")

# The public names: the constant class and its metadata, the creator, and the settings module.
EXPECTED: set[str] = {
    # Classes
    "SimpleConstant",
    "SimpleConstantMetadata",
    # Functions
    "create_constant_class",
    # Modules
    "settings",
}

# Besides the public names the root shows only its sub-packages: which of them are already imported depends on what
# other tests (or the user) imported before, so all of them are listed.
SUBPACKAGES: set[str] = {
    "automate_creators", "metadata", "property_builders", "protocols", "shared_api", "testing", "settings",
}

# Fill in to check that the names are of the right kind (callable, class).
CALLABLES: tuple[str, ...] = ("create_constant_class",)
CLASSES: tuple[str, ...] = ("SimpleConstant", "SimpleConstantMetadata")

# The sub-packages that have an `__all__` of their own, written out by hand (leave it empty if none has one).
DOMAINS: dict[str, set[str]] = {
    "protocols": {
        "alias_typings", "PathTuple", "ValidTypes",
        "SimpleConstantProtocol", "SimpleClassLike", "SimpleClassType",
        "SimpleConstantMetadataProtocol", "SimpleMetadataLike",
        "SimpleConstantMembersProtocol",
        "InstanceBaseProtocol", "AtomInstanceProtocol", "SimpleConstantInstanceProtocol",
        "SimpleInstanceBaseProtocol", "SimpleInstanceLike", "SimpleInstanceType",
        "ClassMethodProtocol",
    },
    "testing": {
        "assert_simple_constant", "TestMixin", "assert_class_inheritance", "assert_immutable_behavior",
        "assert_instance_creation", "assert_mutable_behavior", "assert_user_instance_creation",
        "assert_validate_method", "assert_value_change",
    },
    "shared_api": {
        "process_type", "process_classmethod", "exception_info_for_default", "exception_info_for_classmethod",
        "expected_structure_for_classmethod", "validate_method_is_callable", "validate_method_is_classmethod",
        "validate_hashing_for_default", "create_value_property", "create_value_getter", "raise_locked_value_error", "ATOM_RESERVED_NAMES", "log_value_event",
        "process_validate", "raise_creator_validate_not_valid", "validate_class_name_is_str", "validate_constant_has_default",
        "caller_module", "commit_changes", "plan_state", "write_state", "write_value",
    },
}

# The names of the root that are the very objects of a sub-package: the name and the sub-package it comes from.
ORIGINS: dict[str, str] = {
    "create_constant_class": "automate_creators",
}


def test_the_public_names_are_exactly_the_agreed_ones() -> None:
    assert set(package.__all__) == EXPECTED


def test_no_name_is_listed_twice() -> None:
    assert len(package.__all__) == len(set(package.__all__))


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_every_public_name_exists(name: str) -> None:
    assert hasattr(package, name)


def test_a_star_import_brings_exactly_the_public_names() -> None:
    namespace: dict = {}
    exec(f"from simplibs.{PACKAGE_NAME} import *", namespace)
    namespace.pop("__builtins__")
    assert set(namespace) == EXPECTED


def test_nothing_else_is_public() -> None:
    # Besides the public names, the package shows only its own sub-packages.
    public = {name for name in dir(package) if not name.startswith("_")}
    assert public - set(package.__all__) <= SUBPACKAGES


@pytest.mark.parametrize("name", CALLABLES)
def test_the_functions_are_callable(name: str) -> None:
    assert callable(getattr(package, name))


@pytest.mark.parametrize("name", CLASSES)
def test_the_classes_are_classes(name: str) -> None:
    assert isinstance(getattr(package, name), type)


@pytest.mark.parametrize("domain", sorted(DOMAINS))
def test_a_sub_package_lists_exactly_its_agreed_names(domain: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{domain}")
    assert isinstance(module.__all__, list)
    assert set(module.__all__) == DOMAINS[domain]
    assert len(module.__all__) == len(set(module.__all__))
    assert all(hasattr(module, name) for name in module.__all__)


@pytest.mark.parametrize(("name", "origin"), sorted(ORIGINS.items()))
def test_a_root_name_is_the_very_object_of_its_sub_package(name: str, origin: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{origin}")
    assert getattr(package, name) is getattr(module, name), name


def test_the_package_is_marked_as_typed() -> None:
    assert (Path(package.__file__).parent / "py.typed").is_file()


# Add here, only where the library has them:
#   - the documented values of the root's constants
#   - names that must NOT be in the root (kept in a sub-package), asserted absent
#   - `__main__.py` exists, if the package can be run as a module
