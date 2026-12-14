import logging as std_logging

from simplibs.constant import settings
from simplibs.constant.settings.log_value_event import log_value_event


class Price:
    pass


class Capture(std_logging.Handler):
    def __init__(self) -> None:
        super().__init__(level=std_logging.DEBUG)
        self.messages = []

    def emit(self, record) -> None:
        self.messages.append((record.levelno, record.getMessage()))


def with_logger_level(level):
    logger = std_logging.getLogger("simplibs.constant")
    handler = Capture()
    old_level = logger.level
    logger.addHandler(handler)
    logger.setLevel(level)
    return logger, handler, old_level


def test_there_is_no_callback_by_default() -> None:
    assert settings.on_value_change is None


def test_an_event_without_a_callback_and_with_logging_off_does_nothing() -> None:
    logger, handler, old_level = with_logger_level(std_logging.WARNING)
    try:
        assert log_value_event(Price, 5, "set") is None
    finally:
        logger.removeHandler(handler)
        logger.setLevel(old_level)

    assert handler.messages == []


def test_a_debug_message_with_the_event_the_class_and_the_value_is_logged_when_debug_is_on() -> None:
    logger, handler, old_level = with_logger_level(std_logging.DEBUG)
    try:
        log_value_event(Price, 5, "set")
    finally:
        logger.removeHandler(handler)
        logger.setLevel(old_level)

    assert handler.messages == [(std_logging.DEBUG, "[set] Price = 5")]


def test_the_value_is_shown_with_its_repr() -> None:
    logger, handler, old_level = with_logger_level(std_logging.DEBUG)
    try:
        log_value_event(Price, "text", "set")
    finally:
        logger.removeHandler(handler)
        logger.setLevel(old_level)

    assert handler.messages == [(std_logging.DEBUG, "[set] Price = 'text'")]


def test_the_callback_receives_the_class_the_value_and_the_event(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append((cls, value, event)))

    log_value_event(Price, 7, "set")

    assert received == [(Price, 7, "set")]


def test_the_callback_is_called_even_when_logging_is_off(monkeypatch) -> None:
    received = []
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append(event))
    logger, handler, old_level = with_logger_level(std_logging.WARNING)
    try:
        log_value_event(Price, 1, "reset")
    finally:
        logger.removeHandler(handler)
        logger.setLevel(old_level)

    assert received == ["reset"]
    assert handler.messages == []


def test_the_hook_is_a_public_name_of_the_settings_package() -> None:
    assert "on_value_change" in settings.__all__


def test_the_hook_is_read_when_the_event_happens(monkeypatch) -> None:
    received = []

    log_value_event(Price, 1, "set")
    monkeypatch.setattr(settings, "on_value_change", lambda cls, value, event: received.append(value))
    log_value_event(Price, 2, "set")

    assert received == [2]
