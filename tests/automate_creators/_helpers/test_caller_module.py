import sys

from simplibs.constant.automate_creators._helpers import caller_module

HELPER_MODULE = sys.modules["simplibs.constant.automate_creators._helpers.caller_module"]


def call_from_module(name: str) -> str:
    """Run `caller_module` in a function whose module is called `name`, itself called from here."""
    namespace = {"__name__": name, "caller_module": caller_module}
    exec("def creator():\n    return caller_module()\n", namespace)
    return namespace["creator"]()


def test_the_module_of_the_caller_is_returned() -> None:
    assert caller_module() == __name__


def test_the_frames_of_the_library_are_skipped() -> None:
    assert call_from_module("simplibs.constant.automate_creators.create_constant_class") == __name__
    assert call_from_module("simplibs.object.automate_creators.create_simple_object") == __name__


def test_a_package_of_the_library_is_matched_by_its_whole_name() -> None:
    assert call_from_module("simplibs.objectives.tools") == "simplibs.objectives.tools"


def test_the_package_itself_counts_as_the_library() -> None:
    assert call_from_module("simplibs.constant") == __name__


def test_main_is_returned_when_every_frame_belongs_to_the_library(monkeypatch) -> None:
    class Frame:
        def __init__(self, name, back):
            self.f_globals = {"__name__": name}
            self.f_back = back

    chain = Frame("simplibs.constant.a", Frame("simplibs.object.b", None))
    monkeypatch.setattr(sys, "_getframe", lambda depth: chain)

    assert caller_module() == "__main__"


def test_a_frame_without_a_name_counts_as_main() -> None:
    namespace = {"caller_module": caller_module}
    exec("def creator():\n    return caller_module()\n", namespace)
    namespace.pop("__name__", None)

    assert namespace["creator"]() == "__main__"
