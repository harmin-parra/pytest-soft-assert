from pytest import ExceptionInfo
from typing import Iterable, Optional
from .base_context import BaseExceptionContext
from .common import (
    build_assertion_message,
    exception_tuple_to_str,
    get_exception_details,
    get_matching_type,
    search_matches
)


class RaisesContext(BaseExceptionContext):

    def __init__(
        self,
        owner,
        expected_exception=None,
        expected_match=None,
        msg=None
    ):
        super().__init__(owner, expected_exception, expected_match, msg)

    def __exit__(self, exc_type, exc_value, traceback):
        super().__exit__(exc_type, exc_value, traceback)
        if (
            exc_type is not None and 
            (self.matched_exception_str or self.exceptions == ())
        ):
            if not self.match or search_matches(self.excinfo, self.match):
                return True

        message = _build_default_message(self.exceptions, self.match, self.excinfo)
        if message:
            self.owner._exc.add_note(
                build_assertion_message(message, self.msg)
            )

        return True


#
# Utility functions
#

def _get_exception_details_msg(details: dict[str, Optional[str]]):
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
    if details['args'] and details['notes']:
        message =  f" with value {details['args']} and notes {details['notes']}"
    elif details['args'] and not details['notes']:
        message =  f" with value {details['args']}"
    elif not details['args'] and details['notes']:
        message =  f" with notes {details['notes']}"
    else:
        message = " without value or notes"
    return message


def _build_default_message(
    expected_exception: Iterable[type[[Exception]]],
    expected_match: Optional[str],
    raised_exception: ExceptionInfo
):
    """
    Return the default soft assertion failure message.

    Args:
        expected_exception: Collection of expected exception types to check against.
        expected_match: The string or regex pattern to search for in the exception's value or notes.
        raised_exception: The exception information captured during test execution.

    Returns:
        str: The formatted default failure message.
    """
    message = None
    expected_exception_str = exception_tuple_to_str(expected_exception)
    if raised_exception.type is None:
        if expected_exception and expected_match:
            message = (
                f"Expected exception: {expected_exception_str} "
                f"with match: '{expected_match}', but nothing was raised"
            )
        if expected_exception and not expected_match:
            message = (
                f"Expected exception: {expected_exception_str}, "
                f"but nothing was raised"
            )
        if not expected_exception and expected_match:
            message = (
                f"Expected exception with match: '{expected_match}', "
                f"but nothing was raised"
            )
    else:
        matched_exception_str = get_matching_type(raised_exception.type, expected_exception)
        exc_details = _get_exception_details_msg(get_exception_details(raised_exception))
        raised_exception_str = raised_exception.typename if not matched_exception_str else matched_exception_str
        if expected_exception and expected_match:
            message = (
                f"Expected exception: {expected_exception_str} "
                f"with match '{expected_match}', " 
                f"got: {raised_exception_str}" + exc_details
            )
        if expected_exception and not expected_match:
            message = (
                f"Expected exception: {expected_exception_str}, "
                f"got: {raised_exception_str}"
            )
        if not expected_exception and expected_match:
            message = (
                f"Expected match '{expected_match}', "
                f"got: {raised_exception_str}" + exc_details
            )
    return message 


def _build_default_message2(
    expected_exception: Optional[str],
    expected_match: Optional[str],
    raised_exception: ExceptionInfo
):
    message = None
    if raised_exception.type is None:
        if expected_exception and expected_match:
            message = (
                f"Expected exception: {expected_exception} "
                f"with match: '{expected_match}', but nothing was raised"
            )
        if expected_exception and not expected_match:
            message = (
                f"Expected exception: {expected_exception}, "
                f"but nothing was raised"
            )
        if not expected_exception and expected_match:
            message = (
                f"Expected exception with match: '{expected_match}', "
                f"but nothing was raised"
            )
    else:
        exc_details = _get_exception_details_msg(get_exception_details(raised_exception))
        if expected_exception and expected_match:
            message = (
                f"Expected exception: {expected_exception} "
                f"with match '{expected_match}', " 
                f"got: {raised_exception.typename}" + exc_details
            )
        if expected_exception and not expected_match:
            message = (
                f"Expected exception: {expected_exception}, "
                f"got: {raised_exception.typename}"
            )
        if not expected_exception and expected_match:
            message = (
                f"Expected match '{expected_match}', "
                f"got: {raised_exception.typename}" + exc_details
            )
    return message 
