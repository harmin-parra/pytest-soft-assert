import pytest
import sys
from abc import ABC
from typing import Optional, Any, NoReturn
from ..utils import get_matching_type


class BaseExceptionContext(ABC):
    """ Super class for 'raises' and 'does_not_raise' context managers. """

    def __init__(
        self,
        owner: Any,
        method: str,
        exception: Optional[type[Exception] | tuple[type[Exception]]] = None,
        match: Optional[str] = None,
        msg: Optional[str] = None,
    ):
        # Parameters validation
        _check_constructor_params(method, exception, match)
        # Setting attributes
        self.owner = owner
        self.match = None if match in (None, "", r"^$") else match
        self.msg = msg
        self.exceptions: tuple = tuple()
        if isinstance(exception, tuple):
            self.exceptions = exception
        elif isinstance(exception, type):
            self.exceptions = (exception, )
        self.matched_exception_str = None
        self.excinfo = pytest.ExceptionInfo.for_later()

    def __enter__(self) -> pytest.ExceptionInfo:
        return self.excinfo

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        self.excinfo.fill_unfilled((exc_type, exc_value, traceback))
        if exc_type is not None:
            self.matched_exception_str = get_matching_type(exc_type, self.exceptions)


def _check_constructor_params(method: str, exception, match) -> None | NoReturn:
    """ Validate BaseExceptionContext constructor's parameters. """
    if match in ("", r"^$"):
        print("Empty matches like '' or r'^$' are ignored.", file=sys.stderr)
    if match in (None, "", r"^$") and exception in (None, ()):
        msg = f"soft_assert.{method}: The 'exception' and 'match' parameters cannot be simultaneously None or empty"
        print(msg, file=sys.stderr)
        raise ValueError(msg)
