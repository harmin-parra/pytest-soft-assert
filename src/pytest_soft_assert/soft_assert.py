import pytest
from typing import Literal, Optional
from pytest_soft_assert.raise_context import RaisesContext
from pytest_soft_assert.does_not_raise_context import DoesNotRaiseContext
from .exception import SoftAssertionError
from .common import build_assertion_message


class SoftAssert:

    def __init__(self, fail_mode: Literal['fail', 'xfail'] = "fail"):
        """
        Create a soft assertion instance.
        A soft_assertion failure will result in the following test status:
          - Failed if the soft assertion mode is 'fail'.
          - XFailed if the soft assertion mode is 'xfail'.

        Args:
            fail_mode: The soft assertion mode.
        """
        self._fail_mode: Literal['fail', 'xfail'] = None
        self._already_failed: bool = False
        self._exc: SoftAssertionError = SoftAssertionError()
        if fail_mode not in ('fail', 'xfail'):
            fail_mode = "fail"
        self.set_fail_mode(fail_mode)

    def set_fail_mode(self, fail_mode: Literal['fail', 'xfail']) -> None:
        """
        Set the soft assertion mode.
        A soft_assertion failure will result in the following test status:
          - Failed if the soft assertion mode is 'fail'.
          - XFailed if the soft assertion mode is 'xfail'.

        Args:
            fail_mode: The soft assertion mode.
        """
        if fail_mode in ('fail', 'xfail'):
            self._fail_mode = fail_mode

    def _get_excinfo(self) -> pytest.ExceptionInfo:
        return pytest.ExceptionInfo.from_exc_info((type(self._exc), self._exc, None))

    def assert_all(self) -> None:
        """
        Verify that all supplied verifications are true.

        Raises:
            pytest.fail.Exception: If a verification fails and the soft assertion mode is 'fail'.
            pytest.xfail.Exception: If a verification fails and the soft assertion mode is 'xfail'.
        """
        if self._already_failed:
            return 
        if len(getattr(self._exc, "__notes__", [])) > 0:
            self._already_failed = True
            if self._fail_mode == "fail":
                pytest.fail()
            else:
                pytest.xfail()

    #
    # Method-style verifications
    #

    def verify(self, condition: bool, msg: Optional[str] = None) -> None:
        """
        Verify a condition.

        Args:
            condition: The condition to verify.
            msg: The message to display if the verification fails.
        """
        if not condition:
            self._exc.add_note(build_assertion_message(None, msg))

    def equal(self, actual: object, expected: object, msg: Optional[str] = None) -> None:
        """
        Verify two values are equals.

        Args:
            actual: The first value to compare.
            expected: The second value to compare.
            msg: The message to display if the verification fails.
        """
        if expected != actual:
            if isinstance(expected, str):
                expected = f'{expected}'
            if isinstance(actual, str):
                expected = f'{actual}'
            self._exc.add_note(
                build_assertion_message(f"Expected: {expected}, got: {actual}", msg)
            )

    def not_equal(self, actual: object, unexpected: object, msg: Optional[str] = None) -> None:
        """
        Verify two values are different.

        Args:
            actual: The first value to compare.
            unexpected: The second value to compare.
            msg: The message to display if the verification fails.
        """
        if unexpected == actual:
            if isinstance(unexpected, str):
                unexpected = f'{unexpected}'
            self._exc.add_note(
                build_assertion_message(f"Unexpected: {unexpected}", msg)
            )

    def true(self, condition: bool, msg: Optional[str] = None) -> None:
        """
        Verify a condition is true.

        Args:
            condition: The condition to verify.
            msg: The message to display if the verification fails.
        """
        if not condition:
            self._exc.add_note(
                build_assertion_message(f"Expected: True", msg)
            )

    def false(self, condition: bool, msg: Optional[str] = None) -> None:
        """
        Verify a condition is false.

        Args:
            condition: The condition to verify.
            msg: The message to display if the verification fails.
        """
        if condition:
            self._exc.add_note(
                build_assertion_message(f"Expected: False", msg)
            )

    def none(self, obj: object, msg: Optional[str] = None) -> None:
        """
        Verify a value is None.

        Args:
            obj: The value to verify.
            msg: The message to display if the verification fails.
        """
        if obj is not None:
            self._exc.add_note(
                build_assertion_message(f"Expected: None, got: {obj}", msg)
            )

    def not_none(self, obj: object, msg: Optional[str] = None) -> None:
        """
        Verify a value is not None.

        Args:
            obj : The value to verify.
            msg: The message to display if the verification fails.
        """
        if obj is None:
            self._exc.add_note(
                build_assertion_message(f"Unexpected: None", msg)
            )

    def instance_of(self, obj: object, clazz: type, msg: Optional[str] = None) -> None:
        """
        Verify a value is an instance of class.

        Args:
            obj: The value to verify.
            clazz:  The expected class-type.
            msg: The message to display if the verification fails.
        """
        if not isinstance(obj, clazz):
            self._exc.add_note(
                build_assertion_message(f"Expected: {clazz.__name__}, got: {type(obj).__name__}", msg)
            )

    def not_instance_of(self, obj: object, clazz: type, msg: Optional[str] = None) -> None:
        """
        Verify a value is not an instance of class.

        Args:
            obj: The value to verify.
            clazz:  The unexpected class-type.
            msg: The message to display if the verification fails.
        """
        msg = msg + '\n' if msg else ''
        if isinstance(obj, clazz):
            self._exc.add_note(
                build_assertion_message(f"Unexpected: {clazz.__name__}", msg)
            )

    #
    # Context managers for exception verifications
    #

    def raises(
        self,
        expected_exception: Optional[type[Exception] | tuple[type[Exception]]] = None,
        match: Optional[str] = None,
        msg: str = None
    ):
        """
        Verify that a code block raises an exception type or one of its subclasses.

        Args:
            expected_exception: The exception(s) to verify.
            match: The text or regular expression to verify in the exception string exc_repr and its notes.
            msg: The message to display if the verification fails.

        Yields:
            Exceptioninfo: The information about the captured exception.
        """
        return RaisesContext(
            self,
            expected_exception,
            match,
            msg
        )

    def does_not_raise(
        self,
        unexpected_exception: Optional[type[Exception] | tuple[type[Exception]]] = None,
        match: Optional[str] = None,
        msg: str = None
    ):
        """
        Verify that a code block raises does not raise an exception type or one of its subclasses.

        Args:
            unexpected_exception: The exception(s) to verify.
            match: The text or regular expression to verify in the exception string representation and its notes.
            msg: The message to display if the verification fails.

        Yields:
            Exceptioninfo: The information about the captured exception.
        """
        return DoesNotRaiseContext(
            self,
            unexpected_exception,
            match,
            msg
        )

    '''
    @contextmanager
    def raises(
        self,
        expected_exception: Optional[type[Exception] | tuple[type[Exception]]] = None,
        match: Optional[str] = None,
        msg: Optional[str] = None
    ) -> ExceptionInfo:
        """
        Verify that a code block raises an exception type or one of its subclasses.

        Args:
            expected_exception (type[Exception] | tuple[type[Exception]]): The exception(s) to verify.
            match (str): The text or regular expression to verify in the exception string exc_repr and its notes.
            msg (str): The message to display if the verification fails.

        Yields:
            Exceptioninfo: The information about the captured exception.
        """
        # Make the first argument a tuple
        if expected_exception is None:
            expected_exception = tuple()
        if type(expected_exception) is not tuple:
            expected_exception = (expected_exception, )
        # Build exception(s) name(s) to include in assertion message
        exc_names = [extype.__name__ for extype in expected_exception]
        exc_label = None
        if len(exc_names) == 1:
            exc_label = exc_names[0]
        if len(exc_names) > 1:
            exc_label = f"[{', '.join(exc_names)}]"
        excinfo = pytest.ExceptionInfo.for_later()
        check_match = False
        matched_exc = None

        try:
            yield excinfo
        except Exception as e:
            excinfo.fill_unfilled((type(e), e, e.__traceback__))
            # check against expected exception(s)
            matched_exc = _get_matching_type(type(e), expected_exception)
            if matched_exc:
                # Expected exception was raised → check match later
                check_match = True and match not in (None, "", r'^$')
            elif exc_label is not None:
                # Unexpected exception was raised → record soft failure
                self._exc.add_note(build_assertion_message(
                    f"Expected exception: '{exc_label}', got: '{type(e).__name__}'", msg)
                )
        else:
            # No exception was raised → record soft failure
            if exc_label is not None and match is not None:
                self._exc.add_note(build_assertion_message(
                    f"Expected exception: '{exc_label}' with match: '{match}', but nothing was raised", msg)
                )
            if exc_label is not None and match is None:
                self._exc.add_note(build_assertion_message(
                    f"Expected exception: '{exc_label}', but nothing was raised", msg)
                )
            if exc_label is None and match is not None:
                self._exc.add_note(build_assertion_message(
                    f"Expected exception with match: '{match}', but nothing was raised", msg)
                )

        # Verify match in exception constructor argument(s) and notes
        if check_match and not _search_matches(excinfo, match):
            # No match → record as soft failure
            notes = getattr(excinfo.value, "__notes__", None)
            exc_repr = f"the exception representation '{excinfo.value}'"
            if notes:
                exc_repr += f" or notes {notes}"
            self._exc.add_note(build_assertion_message(
                f"Match '{match}' not found in {exc_repr}'", msg)
            )

    @contextmanager
    def does_not_raise(
        self,
        unexpected_exception: Optional[type[Exception] | tuple[type[Exception]]] = None,
        match: Optional[str] = None,
        msg: Optional[str] = None
    ) -> ExceptionInfo:
        """
        Verify that a code block raises does not raise an exception type or one of its subclasses.

        Args:
            unexpected_exception (type[Exception] | tuple[type[Exception]]): The exception(s) to verify.
            match (str): The text or regular expression to verify in the exception string representation and its notes.
            msg (str): The message to display if the verification fails.

        Yields:
            Exceptioninfo: The information about the captured exception.
        """
        # Make the first argument a tuple
        if unexpected_exception is None:
            unexpected_exception = tuple()
        if type(unexpected_exception) is not tuple:
            unexpected_exception = (unexpected_exception, )
        excinfo = pytest.ExceptionInfo.for_later()
        check_match = False
        exc_raised = None
        match_found = False
        matched_exc = None

        try:
            yield excinfo
        except Exception as e:
            excinfo.fill_unfilled((type(e), e, e.__traceback__))
            matched_exc = _get_matching_type(type(e), unexpected_exception)
            if matched_exc:
                # Unexpected exception was raised → check match later
                exc_raised = type(e).__name__
                check_match = True and match not in (None, "", r'^$')
            if len(unexpected_exception) == 0:
                # First parameter not provided → check match later
                check_match = True and match not in (None, "", r'^$')
            # Check match
            match_found = check_match and _search_matches(excinfo, match)

        # Include super class in exception name for assertion message, if necessary
        if matched_exc and exc_raised != matched_exc:
            exc_raised = f"{exc_raised}({matched_exc})"

        # Record soft failure
        if exc_raised and len(unexpected_exception) > 0 and match is None:
            self._exc.add_note(build_assertion_message(
                f"Unexpected exception: '{exc_raised}'", msg)
            )

        if match_found:
            notes = getattr(excinfo.value, "__notes__", None)
            exc_repr = f"the exception representation '{excinfo.value}'"
            if notes:
                exc_repr += f" or notes {notes}"
            if exc_raised is None or len(unexpected_exception) == 0:
                self._exc.add_note(build_assertion_message(
                    f"Unexpected match '{match}' found in {exc_repr}", msg)
                )
            else:
                self._exc.add_note(build_assertion_message(
                    f"Unexpected exception: '{exc_raised}' and match: '{match}' found in {exc_repr}", msg)
                )
    '''
