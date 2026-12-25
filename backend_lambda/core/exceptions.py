class FlowError(Exception):

    def __init__(
        self,
        status_code: int,
        message: str,
        *,
        missing: list[str] | None = None,
    ) -> None:

        super().__init__(message)

        self.status_code = status_code
        self.message = message
        self.missing = missing