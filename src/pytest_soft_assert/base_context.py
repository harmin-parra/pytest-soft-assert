import pytest
import sys
from abc import ABC
from typing import Optional, Any
from .common import get_matching_type


class BaseExceptionContext(ABC):

    def __init__(
        self,
        owner: Any,
        exception: Optional[type[Exception] | tuple[type[Exception]]] = None,
        match: Optional[str] = None,
        msg: Optional[str] = None
    ):
        # Parameters validation
        if match in ("", r"^$"):
            print("Empty matches like '' or r'^$' are ignored.", file=sys.stderr)
        assert not( match in (None, "", r"^$") and exception in (None, ()) ), "The 'exception' and 'match' parameters cannot be simultaneously None or empty"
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

    def __enter__(self):
        return self.excinfo

    def __exit__(self, exc_type, exc_value, traceback):
        self.excinfo.fill_unfilled((exc_type, exc_value, traceback))
        if exc_type is not None:
            self.matched_exception_str = get_matching_type(exc_type, self.exceptions)
