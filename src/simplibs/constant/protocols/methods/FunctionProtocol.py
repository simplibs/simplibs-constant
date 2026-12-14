from typing import Protocol, Any, runtime_checkable


@runtime_checkable
class FunctionProtocol(Protocol):
    """The attributes of a function that the method checks read."""

    __annotations__: dict[str, Any]
    __defaults__: tuple[Any, ...] | None
    __kwdefaults__: dict[str, Any] | None
    __code__: Any
    __globals__: dict[str, Any]
    __closure__: tuple[Any, ...]
