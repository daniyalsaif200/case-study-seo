from starlette.exceptions import HTTPException
from typing import Optional, Any, Dict


class UniqueKeyViolationException(HTTPException):
    """Exception raised when the unique key constraint is violated"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class ObjectNotFoundException(HTTPException):
    """Exception raised when the object is not found"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class DocumentNotFoundException(HTTPException):
    """Exception raised when the object is not found"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class NonNullableFieldException(HTTPException):
    """Exception raised when the non-nullable field is not provided"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class InvalidTokenException(HTTPException):
    """Exception raised when the token is invalid"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class SessionNotFoundException(HTTPException):
    """Exception raised when the session is not found"""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class BadRequestException(HTTPException):
    """Exception raised for bad requests to the server."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class InvalidFileTypeException(HTTPException):
    """Exception raised when the file type is invalid"""

    def __init__(self, status_code: int, detail: str = "Invalid file type"):
        super().__init__(status_code=status_code, detail=detail)


class MCPError(Exception):
    """Custom exception for MCP-related errors with request ID handling."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        request_id: Optional[str] = None,
        error_response: Optional[Dict[str, Any]] = None,
    ):
        self.status_code = status_code
        self.detail = detail
        self.request_id = request_id
        self.error_response = error_response or {"detail": detail}
        if request_id:
            self.error_response["request_id"] = request_id
        super().__init__(detail)


def add_request_id_to_error_response(response, request_id: str) -> Dict[str, Any]:
    """
    Helper function to add request_id to error response body.

    Args:
        response: The response object (JSONResponse)
        request_id: The request ID from cookies

    Returns:
        Modified response content with request_id
    """
    try:
        import json

        response_content = response.body.decode("utf-8")
        content_dict = json.loads(response_content)

        if isinstance(content_dict, dict):
            content_dict["request_id"] = request_id
            return content_dict
        else:
            # If not a dict, wrap it
            return {"detail": content_dict, "request_id": request_id}
    except (json.JSONDecodeError, TypeError, AttributeError):
        # If JSON parsing fails or response doesn't have expected attributes
        return {
            "detail": str(response)
            if hasattr(response, "__str__")
            else "Unknown error",
            "request_id": request_id,
        }
