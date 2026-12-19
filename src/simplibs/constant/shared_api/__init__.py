# Outers
from .._constants import ATOM_RESERVED_NAMES
from ..property_builders import create_value_property
from ..property_builders.value_helpers import create_value_getter
from ..property_builders.value_helpers._validations import raise_locked_value_error
from ..metadata._validations import validate_hashing_for_default
from ..metadata.init_processors.default._validations import exception_info_for_default
from ..metadata.init_processors.methods import process_classmethod
from ..metadata.init_processors.methods.verifiers._exceptions_helpers import (
    exception_info_for_classmethod,
    expected_structure_for_classmethod,
)
from ..metadata.init_processors.methods.verifiers.classmethod._validations import (
    validate_method_is_callable,
    validate_method_is_classmethod,
)
from ..metadata.init_processors.type import process_type
from ..settings.log_value_event import log_value_event
from .._writing import commit_changes, plan_state, write_state, write_value
from ..automate_creators._helpers import caller_module, process_validate
from ..automate_creators._validations import (
    raise_creator_validate_not_valid,
    validate_class_name_is_str,
    validate_constant_has_default,
)

__all__ = [
    # metadata: the processors and checks of a constant class
    "process_type",
    "process_classmethod",
    "exception_info_for_default",
    "exception_info_for_classmethod",
    "expected_structure_for_classmethod",
    "validate_method_is_callable",
    "validate_method_is_classmethod",
    "validate_hashing_for_default",
    # logic: the builders of the value property
    "create_value_property",
    "create_value_getter",
    "raise_locked_value_error",
    # values and settings
    "ATOM_RESERVED_NAMES",
    "log_value_event",
    # writing: the two-phase write every layer goes through. The layers above may read `_value`,
    # `_owner` and `_locked` of an instance; they store `_value` only through these functions.
    "plan_state",
    "commit_changes",
    "write_state",
    "write_value",
    # tools: the steps of the creators
    "process_validate",
    "caller_module",
    "raise_creator_validate_not_valid",
    "validate_class_name_is_str",
    "validate_constant_has_default",
]


_DESIGN_NOTES = """
# Shared API Sub-Package

## Purpose
What a layer built on `constant` may import from it, in one place. `simplibs-object` and the libraries above
it build their own metadata, properties and creators from these parts, and they do not reach into the folders
of this library by their paths.

## Not Exported From the Root
The root of the library is for the people who write constant classes. This folder is for the people who write
layers, so it has its own entrance (`from simplibs.constant.shared_api import ...`) and its own `__all__`.

## An Exception to the Underscore Rule
The parts live where the guide puts them: in the lowest parent of the code that uses them, many of them in
folders with a leading underscore. This folder is the one place that imports across those folders. A part is
shared by its name here, and the folder it lives in can change without a change in the layers above.

## Internal Components Registry

| Component                              | Type     | Description                                                     |
| :------------------------------------- | :------- | :-------------------------------------------------------------- |
| `process_type`                         | Function | Read and check the `_type` of a class.                          |
| `process_classmethod`                  | Function | Verify a classmethod against its contract and run it once.      |
| `exception_info_for_default`           | Function | What the `_default` errors share.                               |
| `exception_info_for_classmethod`       | Function | What the method errors share.                                   |
| `expected_structure_for_classmethod`   | Function | The lines that show the expected shape of a classmethod.        |
| `validate_method_is_callable`          | Function | The declared method is callable.                                |
| `validate_method_is_classmethod`       | Function | The declared method is a `@classmethod`.                        |
| `validate_hashing_for_default` | Function | The default of an instance can be hashed.                     |
| `create_value_property`                | Function | The `value` property of an instance class.                      |
| `create_value_getter`                  | Function | The getter of the `value` property.                             |
| `raise_locked_value_error`             | Function | The error for a write to a locked value.                        |
| `ATOM_RESERVED_NAMES`                  | Constant | Names an atom instance reserves.                                |
| `log_value_event`                      | Function | Log a value event and call the hook of the user.                |
| `process_validate`                     | Function | Give a validation callable the same signature.                  |
| `raise_creator_validate_not_valid`     | Function | The rule of the creator cannot be used.                         |
| `validate_class_name_is_str`           | Function | `class_name` is a non-empty string.                             |
| `validate_constant_has_default`        | Function | The default is neither `UNSET` nor `None`.                      |
"""
