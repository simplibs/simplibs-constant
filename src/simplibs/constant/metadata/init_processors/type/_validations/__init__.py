# Inners
from .validate_type_is_defined import validate_type_is_defined
from .validate_type_is_not_none import validate_type_is_not_none
from .validate_type_is_not_empty import validate_type_is_not_empty
from .raise_validate_type_is_not_valid import raise_validate_type_is_not_valid
from .validate_type_from_tuple_is_not_none import validate_type_from_tuple_is_not_none
from .validate_type_tuple_is_not_nested import validate_type_tuple_is_not_nested
from .raise_union_type_contain_none import raise_union_type_contain_none
from .raise_type_refuses_isinstance import raise_type_refuses_isinstance


_DESIGN_NOTES = """
# Validations Sub-Package

## Purpose
The errors about `_type`.

## Internal Components Registry

| Component                              | Type     | Description                          |
| :------------------------------------- | :------- | :----------------------------------- |
| `validate_type_is_defined`             | Function | `_type` is defined.                  |
| `validate_type_is_not_none`            | Function | `_type` is not `None`.               |
| `validate_type_is_not_empty`           | Function | `_type` is not empty.                |
| `raise_validate_type_is_not_valid`     | Function | `_type` has no valid form.           |
| `validate_type_from_tuple_is_not_none` | Function | No `None` in a tuple.                |
| `validate_type_tuple_is_not_nested`    | Function | The tuple is flat.                   |
| `raise_union_type_contain_none`        | Function | No `NoneType` in a union.            |
| `raise_type_refuses_isinstance`        | Function | `isinstance` cannot use the type.    |
| `_exception_info_for_type`             | Function | Private: the facts the errors share. |
"""
