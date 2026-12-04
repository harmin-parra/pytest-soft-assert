from .base_context import (
    BaseExceptionContext,
    build_assertion_message,
    get_matching_type,
    search_matches,
)


class DoesNotRaiseContext(BaseExceptionContext):
    def __init__(self, owner, unexpected_exception=None,
                 match=None, msg=None):
        super().__init__(owner, match, msg)

        if unexpected_exception is None:
            unexpected_exception = ()

        if not isinstance(unexpected_exception, tuple):
            unexpected_exception = (unexpected_exception,)

        self.unexpected_exception = unexpected_exception

    def __exit__(self, exc_type, exc_value, traceback):

        if exc_type is None:
            return False

        self._fill_excinfo(exc_type, exc_value, traceback)

        matched_exc = get_matching_type(
            exc_type, self.unexpected_exception
        )

        exc_raised = None
        match_found = False

        if matched_exc:
            exc_raised = exc_type.__name__

        if not self.unexpected_exception or matched_exc:
            if self.match not in (None, "", r"^$"):
                match_found = search_matches(
                    self.excinfo, self.match
                )

        if matched_exc and exc_raised != matched_exc:
            exc_raised = f"{exc_raised}({matched_exc})"

        if (
            exc_raised
            and self.unexpected_exception
            and self.match is None
        ):
            self.owner._exc.add_note(
                build_assertion_message(
                    f"Unexpected exception: '{exc_raised}'",
                    self.msg
                )
            )

        if match_found:
            if exc_raised is None or not self.unexpected_exception:
                message = (
                    f"Unexpected match '{self.match}' found in "
                    f"{self._exception_repr()}"
                )
            else:
                message = (
                    f"Unexpected exception: '{exc_raised}' "
                    f"and match: '{self.match}' found in "
                    f"{self._exception_repr()}"
                )

            self.owner._exc.add_note(
                build_assertion_message(message, self.msg)
            )

        return False
