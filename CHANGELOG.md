# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.0.0] - 2026-12-19

The first stable release. The API of 0.1.0 stays, except for what is listed under **Breaking changes**. The
write of a value was rebuilt: it checks everything first and stores afterwards, so a refused write changes
nothing, and a composite of a layer above never holds a value its parts do not give.

### ⚠️ Breaking changes

* **The write of a value** goes through `write_value` / `write_state` (`plan_state` checks, `commit_changes` stores). `create_root_value_setter` and the method `_root_value_setter(value, recalculate_up)` are gone; an atom has `_plan_down(value, pairs)` instead (mutable variant only). A layer built on `constant` writes through the shared API and provides `_plan_down` and, for a composite, `_compose`
* **A refused write changes nothing.** Before, a value could be stored in one node before another node refused it; now the whole tree is checked first
* **Every node that changed is reported**, once, after all of them were stored (`settings.on_value_change`): an inner node and the composites above it, not only the instance that was written to
* **Reserved names of an atom** follow `simplibs-base` 1.0.0: `_clone`, `_copy_values` and `_carry_state` are reserved, `_plan_down` replaces `_root_value_setter`, and `init_mixins` stays reserved for a declared class. A class or a mixin that used one of these names is refused
* **A constant instance has no call.** `AtomInstanceProtocol` and `SimpleConstantInstanceProtocol` no longer list `__call__` (an instance cannot be called), so a real instance can meet them in a static check. They remain for typing only (`isinstance` raises `TypeError`)
* **`normalize` takes the shortcut for the default only for the exact type of the default**: `True` is validated like any other value for a default `1` and is returned as it is

### ✨ Added

* `_writing/` — `write_value`, `write_state`, `plan_state`, `commit_changes` (all four in the shared API), the hooks `plan_down` (`_plan_down`) and `copy_atom` (`_copy_values`), and `rule_declared`
* **A composite holds what its parts give.** `plan_state` takes the value a composite calculates from its parts: it has to be of the type of the composite, and to pass its `_validate` **when the class declares one** (a class without a rule pays only for the type). A value that cannot be split exactly reads back as the value its parts give
* Copying an instance (`copy.copy`, `copy.deepcopy`) takes over the value and the lock, through the hook `_copy_values` of `simplibs-base` 1.0.0
* `SimpleConstantMembersProtocol` — what a constant class and its instance have in common, without the call of the class
* `caller_module()` in the shared API and the parameter `module` of `create_constant_class`
* A debug line to the logger `simplibs.constant` when a rule raises an exception that is not a card and the answer is `False` (`return_bool=True`)
* `docs/README_CONSTANT_WRITING.md`

### 🔧 Changed

* `caller_module` compares the library packages by their whole name (`simplibs.objectives` is not `simplibs.object`)
* The cards with more than one sentence give `problem` and `context` as tuples, as in `simplibs-base`
* The `shared_api` has 22 parts (17 in 0.1.0)
* Dependencies: `simplibs-base>=1.0.0,<2` (the copy hooks are part of it) and `simplibs-exception>=1.3.0`; the Development Status is *Production/Stable*

---

## [0.1.0] - 2026-12-13

### ✨ Added

#### Root (`simplibs.constant`)

* `SimpleConstant` — the base of every constant class: one value of one type, a default and an optional rule `_validate`; offers `validate_type`, `validate`, `is_valid`, `normalize` and `bool_or_raise_validate_error`
* `SimpleConstantMetadata` — the metadata of a constant class: the type, the default, the verified rule and the two atom classes
* `create_constant_class(class_name, default, value_type=UNSET, validate=UNSET)` — a constant class from a call, checked like one written by hand
* `settings` — the module with the hook `on_value_change`

#### `metadata/`

* `init_processors/type/` — `process_type(owner_class)` reads `_type` (a class, a union, `typing.Union` or a flat tuple) and refuses what `isinstance` cannot use
* `init_processors/default/` — `process_default_for_constant(default_type, owner_class)` checks `_default` against the type
* `init_processors/methods/` — `process_classmethod(method_name, expected_params, …, owner_class)` checks a classmethod against its contract (names, count, defaults) and runs it once
* `atom_class/` — `make_atom_class(meta, *, mutable=True)` builds the class of the instances, with `_root_value_setter` for the mutable variant

#### `property_builders/`

* `create_value_property(meta, *, mutable=True, path=None)` — the `value` property; an immutable instance refuses a write with the library's card
* `create_value_getter(meta, path)` and `create_value_setter(meta, path=None)` — its getter and its setter
* `raise_locked_value_error(value, instance)` — the card for a write to a locked or an immutable instance

#### `automate_creators/`

* `process_validate(validate, class_name)` — gives a rule the signature of `_validate`: a callable of one value is wrapped
* `raise_creator_validate_not_valid(validate, class_name)` — the card for a rule that cannot be used
* `validate_class_name_is_str(class_name)` and `validate_constant_has_default(class_name, default)` — the checks of the arguments of the creator

#### `settings/`

* `on_value_change` — the hook `(cls, value, event)` called after a real change of a value
* `log_value_event(cls, value, event)` — a debug line to the logger `simplibs.constant` and the call of the hook

#### `protocols/`

* Shapes for annotations: `SimpleConstantProtocol`, `SimpleConstantMetadataProtocol`, `AtomInstanceProtocol`, `SimpleConstantInstanceProtocol`, `ClassMethodProtocol`, the `Like` and `Type` names of them, `InstanceBaseProtocol`, `SimpleInstanceBaseProtocol` and the aliases `PathTuple` and `ValidTypes`; the instance protocols are for typing only (`isinstance` raises `TypeError`)

#### `shared_api/`

* The 17 parts a layer built on `constant` may import: 8 of `metadata`, 3 of the value property, `ATOM_RESERVED_NAMES`, `log_value_event` and 4 of the creators

#### `testing/`

* `assert_simple_constant(subtests, test_class, *, …)` — the standard suite for a constant class, in three stages
* `assert_class_inheritance`, `assert_user_instance_creation`, `assert_instance_creation`, `assert_value_change`, `assert_mutable_behavior`, `assert_immutable_behavior` and `assert_validate_method` — the single asserts it is built from
* `TestMixin` — the synthetic mixin that checks the machinery of mixins reaches the instance

#### Exceptions

* The library raises the cards of `simplibs-exception` through `SimpleDefinitionError`, `SimpleInitializationError` and `SimpleRuntimeError`; every card is also an instance of a standard exception (`TypeError`, `ValueError`, `AttributeError`)
* Error names: `CONSTANT_CREATOR_CLASS_NAME_NOT_STR_ERROR`, `CONSTANT_CREATOR_DEFAULT_MISSING_ERROR`, `CONSTANT_CREATOR_VALIDATE_NOT_VALID_ERROR`, `CONSTANT_DEFAULT_IS_NONE_ERROR`, `CONSTANT_DEFAULT_NOT_DEFINED_ERROR`, `CONSTANT_DEFAULT_REJECTED_BY_VALIDATE_ERROR`, `CONSTANT_DEFAULT_TYPE_MISMATCH_ERROR`, `CONSTANT_META_UNHASHABLE_DEFAULT_ERROR`, `CONSTANT_METHOD_ARGS_COUNT_ERROR`, `CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR`, `CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR`, `CONSTANT_METHOD_DRY_RUN_RAISED_ERROR`, `CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR`, `CONSTANT_METHOD_NOT_CALLABLE_ERROR`, `CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR`, `CONSTANT_METHOD_PARAMS_MISMATCH_ERROR`, `CONSTANT_METHOD_PLACEHOLDER_PARAMS_ERROR`, `CONSTANT_METHOD_RETURN_TYPE_ERROR`, `CONSTANT_TYPE_IS_EMPTY_ERROR`, `CONSTANT_TYPE_IS_NONE_ERROR`, `CONSTANT_TYPE_NOT_DEFINED_ERROR`, `CONSTANT_TYPE_NOT_VALID_ERROR`, `CONSTANT_TYPE_TUPLE_CONTAINS_NONE_ERROR`, `CONSTANT_TYPE_TUPLE_NESTED_ERROR`, `CONSTANT_TYPE_UNION_CONTAINS_NONE_ERROR`, `CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR`, `CONSTANT_VALIDATE_INVALID_RETURN_ERROR`, `CONSTANT_VALIDATE_REJECTED_VALUE_ERROR`, `CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR`, `CONSTANT_VALUE_IS_NONE_ERROR`, `CONSTANT_VALUE_LOCKED_ERROR`, `CONSTANT_VALUE_NOT_HASHABLE_ERROR`, `CONSTANT_VALUE_NOT_OF_TYPE_ERROR`

#### Typing

* `py.typed` marker — the package ships its type information (declared in `package-data`, so it is part of the built wheel)

#### Documentation

* Main `README.md` with a quick start in four levels, the package structure, a quick reference and the table of error names
* Detailed references in `docs/`: `README_CONSTANT_SIMPLE_CONSTANT.md` (the class and its five classmethods), `README_CONSTANT_SIMPLE_CONSTANT_METADATA.md` (the metadata), `README_CONSTANT_PROPERTY_BUILDERS.md` (the value property), `README_CONSTANT_AUTOMATE_CREATORS.md` (`create_constant_class`), `README_CONSTANT_SETTINGS.md` (the log and the hook), `README_CONSTANT_PROTOCOLS.md` (the shapes), `README_CONSTANT_SHARED_API.md` (the parts for the layers above), `README_CONSTANT_TESTING.md` (the test kit), and in `docs/metadata/`: `README_CONSTANT_TYPE_AND_DEFAULT.md`, `README_CONSTANT_CLASSMETHOD.md` and `README_CONSTANT_ATOM_CLASS.md`

#### Tests & CI

* Test suite with 100 % coverage
* GitHub Actions workflow (`.github/workflows/tests.yml`) running the test suite with coverage on Linux, Windows and macOS with Python 3.11, 3.12, 3.13 and 3.14, and a `tests` badge in the README
* `dev` extra: `pytest>=9.0` and `pytest-cov>=5.0`; `testing` extra: `pytest>=9.0`, for the test kit

#### Dependencies

* `simplibs-base` — the metaclass, the metadata and the instance machinery that constants are built on
* `simplibs-exception` — the error cards (`SimpleError` is the root of the exceptions of the family)
* `simplibs-sentinels` — `UNSET`, the "no value" marker

---

## Legend

* 🔄 **Changed** — modifications to existing functionality
* ✨ **Added** — new features and components
* 🐛 **Fixed** — bug fixes
* 📋 **Improved** — enhancements to existing features
* ⚠️ **Deprecated** — deprecated functionality (not used yet in this project)
* 🗑️ **Removed** — removed functionality (not used yet in this project)
