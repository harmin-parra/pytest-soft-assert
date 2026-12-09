import pytest
import re
import sys
from pytest import ExceptionInfo
from types import TracebackType
from typing import Iterable, Optional


def get_matching_type(arg: type[Exception], collection: Iterable[type[[Exception]]]) -> Optional[str]:
    """
    Return the formatted name of an exception type if it or a superclass is in the collection.

    Args:
        arg: The exception class to check.
        collection: An iterable of exception classes to match against.

    Returns:
        The formatted string representation of the match, or None if no match is found:
            - '<arg_name>' if `arg` itself is in `collection` (e.g., 'ValueError').
            - '<arg_name>(<superclass_name>)' if a superclass of `arg` is in `collection`
              (e.g., 'ZeroDivisionError(ArithmeticError)').
    """
    matched_type = None
    label = None
    for elem in collection:
        if arg is elem or issubclass(arg, elem):
            matched_type = elem
    if matched_type is not None:
        label = arg.__name__
        if arg is not matched_type:
            label += f"({matched_type.__name__})"
    return label


def search_matches(excinfo: pytest.ExceptionInfo, match: Optional[str]) -> bool:
    """
    Check if the exception's constructor arguments (args) or notes (__notes__) contain a match.
    """
    if match is None:
        return False
    # search in exceptions constructor arguments
    for arg in excinfo.value.args:
        result = re.search(match, str(arg))
        if result:
            return True
    # search in exceptions notes
    notes = getattr(excinfo.value, "__notes__", [])
    for note in notes:
        result = re.search(match, note)
        if result:
            return True
    return False


def build_assertion_message(reason: Optional[str] = None, msg: Optional[str] = None) -> str:
    """
    Build the soft assertion failure message.
    Combines the default soft assertion message with the custom message, if provided.
    """
    message = f"SoftAssertionError: {reason}" if reason else "SoftAssertionError"
    message = f"{message}\n    {msg}" if msg else message
    return message


def get_exception_details(exception: ExceptionInfo) -> dict[str, Optional[str]]:
    """
    Return the exception's constructor arguments and notes as a dictionary.

    Returns:
        dict: A dictionary with `'args'` and `'notes'` keys mapping to
        their formatted string representations.
    """
    result = {"args": None, "notes": None}
    if exception is None or exception.type is None:
        return result
    args = None
    if exception.value.args:
        args = "(" + ", ".join(str(item) for item in exception.value.args) + ")"
    notes = getattr(exception.value, "__notes__", None)
    result["args"] = args
    result["notes"] = str(notes) if notes else None
    return result


def exception_tuple_to_str(exceptions: Iterable[type[[Exception]]]) -> Optional[str]:
    """
    Return the string representation of a collection of exception types.
    """
    exc_list: list = [exc_type.__name__ for exc_type in exceptions]
    exc_str: Optional[str] = None
    if len(exc_list) == 1:
        exc_str = exc_list[0]
    elif len(exc_list) > 1:
        exc_str = f"[{', '.join(exc_list)}]"
    return exc_str


def make_exc_info(exc: BaseException) -> pytest.ExceptionInfo[BaseException]:
    """ Build a dummy tracebackType instance. """
    tb = exc.__traceback__
    if tb is None:
        frame = sys._getframe(1)  # caller's frame, not this helper
        tb = TracebackType(None, frame, frame.f_lasti, frame.f_lineno)
    return pytest.ExceptionInfo.from_exc_info((type(exc), exc, tb))
