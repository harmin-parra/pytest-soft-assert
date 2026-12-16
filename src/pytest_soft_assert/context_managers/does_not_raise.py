from pytest import ExceptionInfo
from typing import Iterable, Optional
from .base import BaseExceptionContext
from ..utils import (
    build_assertion_message,
    get_exception_details,
    get_matching_type,
    search_matches
)


class DoesNotRaiseContext(BaseExceptionContext):

    def __init__(
        self,
        owner,
        unexpected_exception=None,
        unexpected_match=None,
        msg=None
    ):
        super().__init__(owner, "does_not_raise", unexpected_exception, unexpected_match, msg)

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        super().__exit__(exc_type, exc_value, traceback)

        if exc_type is None:
            return True

        matched_regex = False
        if self.matched_exception_str or not self.exceptions:
            if self.match:
                matched_regex = search_matches(self.excinfo, self.match)

        if (not self.matched_exception_str or self.match) and not matched_regex:
            return True

        message = _build_default_message(self.exceptions, self.match, self.excinfo, matched_regex)
        if message:
            self.owner._exc.add_note(
                build_assertion_message(message, self.msg)
            )

        return True


#
# Utility functions
#

def _get_exception_details_msg(details: dict[str, Optional[str]]) -> str:
    """
    Return the last part of the soft assertion failure message containing
    the constructor arguments and notes of the raised exception.

    Args:
        details: A dictionary with `'args'` and `'notes'` keys
                 containing the information of the raised exception.

    Returns:
        The last part of the soft assertion failure message.
    """
    message = ""
    if details['args'] is None and details['notes'] is None:
        return message
    elif details['args'] is not None and details['notes'] is not None:
        message = f"the exception value {details['args']} or notes {details['notes']}"
    elif details['args'] is not None and details['notes'] is None:
        message = f"the exception value {details['args']}"
    elif details['args'] is None and details['notes'] is not None:
        message = f"the exception notes {details['notes']}"
    return message


def _build_default_message(
    unexpected_exception: Iterable[type[[Exception]]],
    unexpected_match: Optional[str],
    raised_exception: ExceptionInfo,
    matched_regex: bool
) -> str:
    """
    Return the default soft assertion failure message.

    Args:
        unexpected_exception: Collection of unexpected exception types to check against.
        unexpected_match: The string or regex pattern to search for in the exception's value or notes.
        raised_exception: The exception information captured during test execution.
        matched_regex: True if the raised exception's value or notes matched `unexpected_match`.

    Returns:
        The formated default failure message.
    """
    message = None
    unexpected_match = unexpected_match if matched_regex else None
    matched_exception_str = get_matching_type(raised_exception.type, unexpected_exception)
    exc_details = _get_exception_details_msg(get_exception_details(raised_exception))
    if matched_exception_str and unexpected_match:
        message = (
            f"Unexpected exception: {matched_exception_str} "
            f"with match: '{unexpected_match}' found in "
            f"{exc_details}"
        )
    elif matched_exception_str and not unexpected_match:
        message = f"Unexpected exception: {matched_exception_str}"
    elif not matched_exception_str and unexpected_match:
        message = (
            f"Unexpected match '{unexpected_match}' found in "
            f"{exc_details}"
        )
    return message
