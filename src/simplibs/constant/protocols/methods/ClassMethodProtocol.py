from typing import Protocol, Any, runtime_checkable, Callable
# Inners
from .FunctionProtocol import FunctionProtocol


@runtime_checkable
class ClassMethodProtocol(Protocol):
    """The shape of a method bound to its class: the function, the class and the call.

    Attributes:
        __func__: The function behind the method.
        __self__: The class the method is bound to.
    """

    __func__: FunctionProtocol
    __self__: type
    __call__: Callable[..., Any]


_DESIGN_NOTES = """
# ClassMethodProtocol — A Bound classmethod

## Purpose
The annotation of `bound_method` in the verifiers: the function behind it (`__func__`), the class
(`__self__`) and the call. `FunctionProtocol` has its own file, as one class belongs to one file.
"""
