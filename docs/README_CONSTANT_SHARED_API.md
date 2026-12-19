# 🧷 `constant/shared_api` — For the Layers Built on `constant`

**The twenty-two parts a layer above may import from `constant`, in one place, so it never reaches into the
folders of this library by their paths.**

`shared_api/` is the entrance for the people who write **layers** (such as
[`simplibs-object`](https://pypi.org/project/simplibs-object/)), as the root of the library is for the
people who write constant classes. It re-exports parts that live in other folders, many of them private
(with a leading underscore); this folder is the one place that imports across them. A part is shared by its
name here, so the folder it lives in can change without a change in the layers above.

```python
from simplibs.constant.shared_api import process_type, process_classmethod, create_value_property
```

*(It is not exported from the root of `simplibs.constant`; import it by its own path.)*

---

## A note on what a layer does with it

A layer above builds its own metadata, properties and creators from these parts: it checks its own
classmethods with `process_classmethod` and the two `validate_method_*`, gives its inner nodes a `value`
property with `create_value_property(..., path=...)`, logs its own events with `log_value_event`, and
treats the rules of its creator with `process_validate`. For a write it uses `write_value` and `write_state`:
they check everything first and store afterwards, so a refused write leaves the whole tree as it was. The cards it raises then look like the cards of
`constant`.

---

## 🧭 Table of Contents

* [`metadata` — the processors and checks of a constant class](#metadata--the-processors-and-checks-of-a-constant-class)
* [`logic` — the builders of the value property](#logic--the-builders-of-the-value-property)
* [`writing` — the write of a value](#writing--the-write-of-a-value)
* [`values and settings`](#values-and-settings)
* [`tools` — the steps of the creators](#tools--the-steps-of-the-creators)
* [Quick reference — all 22 names](#quick-reference--all-22-names)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-shared_api--for-the-layers-built-on-constant)

---

## `metadata` — the processors and checks of a constant class

| Name                                   | Lives in                                         | Described in |
|----------------------------------------|--------------------------------------------------|--------------|
| `process_type`                         | `metadata/init_processors/type/`                 | [card](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#process_type) |
| `exception_info_for_default`           | `metadata/init_processors/default/_validations/` | [card](metadata/README_CONSTANT_TYPE_AND_DEFAULT.md#exception_info_for_default) |
| `process_classmethod`                  | `metadata/init_processors/methods/`              | [card](metadata/README_CONSTANT_CLASSMETHOD.md#process_classmethod) |
| `exception_info_for_classmethod`       | `…/methods/verifiers/_exceptions_helpers/`       | [card](metadata/README_CONSTANT_CLASSMETHOD.md#exception_info_for_classmethod) |
| `expected_structure_for_classmethod`   | `…/methods/verifiers/_exceptions_helpers/`       | [card](metadata/README_CONSTANT_CLASSMETHOD.md#expected_structure_for_classmethod) |
| `validate_method_is_callable`          | `…/methods/verifiers/classmethod/_validations/`  | [card](metadata/README_CONSTANT_CLASSMETHOD.md#validate_method_is_callable-validate_method_is_classmethod) |
| `validate_method_is_classmethod`       | `…/methods/verifiers/classmethod/_validations/`  | [card](metadata/README_CONSTANT_CLASSMETHOD.md#validate_method_is_callable-validate_method_is_classmethod) |
| `validate_hashing_for_default`         | `metadata/_validations/`                         | [card](README_CONSTANT_SIMPLE_CONSTANT_METADATA.md#validate_hashing_for_default) |

[▲ Back to top](#-table-of-contents)

---

## `logic` — the builders of the value property

| Name                       | Lives in                                       | Described in |
|----------------------------|------------------------------------------------|--------------|
| `create_value_property`    | `property_builders/`                           | [card](README_CONSTANT_PROPERTY_BUILDERS.md#create_value_property) |
| `create_value_getter`      | `property_builders/value_helpers/`             | [card](README_CONSTANT_PROPERTY_BUILDERS.md#create_value_getter) |
| `raise_locked_value_error` | `property_builders/value_helpers/_validations/` | [card](README_CONSTANT_PROPERTY_BUILDERS.md#raise_locked_value_error) |

[▲ Back to top](#-table-of-contents)

---

## `writing` — the write of a value

| Name             | Lives in    | Described in |
|------------------|-------------|--------------|
| `write_value`    | `_writing/` | [card](README_CONSTANT_WRITING.md#write_value) |
| `write_state`    | `_writing/` | [card](README_CONSTANT_WRITING.md#write_state) |
| `plan_state`     | `_writing/` | [card](README_CONSTANT_WRITING.md#plan_state) |
| `commit_changes` | `_writing/` | [card](README_CONSTANT_WRITING.md#commit_changes) |

[▲ Back to top](#-table-of-contents)

---

## `values and settings`

| Name                  | Lives in            | Described in |
|-----------------------|---------------------|--------------|
| `ATOM_RESERVED_NAMES` | `_constants/`       | [card](metadata/README_CONSTANT_ATOM_CLASS.md#atom_reserved_names) |
| `log_value_event`     | `settings/`         | [card](README_CONSTANT_SETTINGS.md#log_value_event) |

[▲ Back to top](#-table-of-contents)

---

## `tools` — the steps of the creators

| Name                            | Lives in                          | Described in |
|---------------------------------|-----------------------------------|--------------|
| `process_validate`              | `automate_creators/_helpers/`     | [card](README_CONSTANT_AUTOMATE_CREATORS.md#process_validate) |
| `raise_creator_validate_not_valid` | `automate_creators/_validations/` | [card](README_CONSTANT_AUTOMATE_CREATORS.md#raise_creator_validate_not_valid) |
| `validate_class_name_is_str`    | `automate_creators/_validations/` | [card](README_CONSTANT_AUTOMATE_CREATORS.md#validate_class_name_is_str) |
| `validate_constant_has_default` | `automate_creators/_validations/` | [card](README_CONSTANT_AUTOMATE_CREATORS.md#validate_constant_has_default) |
| `caller_module`                 | `automate_creators/_helpers/`     | [card](README_CONSTANT_AUTOMATE_CREATORS.md#caller_module) |

[▲ Back to top](#-table-of-contents)

---

## Quick reference — all 22 names

| Group                | Functions | Constants | Names                                                                    |
|----------------------|-----------|-----------|--------------------------------------------------------------------------|
| `metadata`           | 8         | 0         | `process_type`, `process_classmethod`, `exception_info_for_default`, `exception_info_for_classmethod`, `expected_structure_for_classmethod`, `validate_method_is_callable`, `validate_method_is_classmethod`, `validate_hashing_for_default` |
| `logic`              | 3         | 0         | `create_value_property`, `create_value_getter`, `raise_locked_value_error` |
| `writing`            | 4         | 0         | `write_value`, `write_state`, `plan_state`, `commit_changes`             |
| `values and settings` | 1        | 1         | `ATOM_RESERVED_NAMES`, `log_value_event`                                 |
| `tools`              | 5         | 0         | `process_validate`, `raise_creator_validate_not_valid`, `validate_class_name_is_str`, `validate_constant_has_default`, `caller_module` |
| **Total**            | **21**    | **1**     | **22**                                                                   |

[▲ Back to top](#-table-of-contents)

---

## Errors of this package

It raises no errors of its own: every part raises the cards described on its own page.

[⬅️ Back to main README](../README.md#-shared_api--for-the-layers-built-on-constant)
