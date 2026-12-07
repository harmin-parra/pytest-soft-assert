class SoftAssertionError(Exception):

    def __str__(self) -> str:
        """ The string representation """
        return "\n\n".join(getattr(self, "__notes__", []))
