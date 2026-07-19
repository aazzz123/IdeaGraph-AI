from __future__ import annotations


class IdeaGraphError(Exception):
    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundError(IdeaGraphError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=404)


class ValidationError(IdeaGraphError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=422)


class WorkflowConflictError(IdeaGraphError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409)

