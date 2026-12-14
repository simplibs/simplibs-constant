from simplibs.constant.metadata.init_processors.type._validations._exception_info_for_type import _exception_info_for_type


def test_the_info_names_the_class_the_context_and_the_acceptable_definitions() -> None:
    owner = type("Price", (), {})

    assert _exception_info_for_type(owner) == (
        "Price",
        "Metadata validation for: Price._type",
        (
            "Acceptable definitions:",
            "class Price(SimpleConstant):",
            "    _type = int",
            "    _type = int | str",
            "    _type = (int, str)",
            "    ...",
        ),
    )


def test_the_example_names_the_nearest_core_class_that_is_not_the_system_base() -> None:
    system_base = type("SimpleBase", (), {"__core_class__": True})
    layer = type("SimpleObject", (system_base,), {"__core_class__": True})
    owner = type("Price", (layer,), {})

    assert _exception_info_for_type(owner)[2][1] == "class Price(SimpleObject):"


def test_a_class_without_a_core_parent_gets_the_constant_in_the_example() -> None:
    assert _exception_info_for_type(type("Price", (), {}))[2][1] == "class Price(SimpleConstant):"


def test_the_core_marker_is_read_from_the_own_body_of_the_parent_only() -> None:
    core = type("SimpleObject", (), {"__core_class__": True})
    middle = type("Middle", (core,), {})
    owner = type("Price", (middle,), {})

    assert _exception_info_for_type(owner)[2][1] == "class Price(SimpleObject):"
