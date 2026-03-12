from enum import Enum


class ErrorCodes(str, Enum):
    AUTHENTICATION_REQUIRED = "Authentication required."
    AUTHORIZATION_FAILED = "Authorization failed. User has no access."
    INVALID_TOKEN = "Invalid token."
    TOKEN_EXPIRED = "Token expired."
    INVALID_CREDENTIALS = "Invalid credentials."
    EMAIL_TAKEN = "Email is already taken."
    REFRESH_TOKEN_NOT_VALID = "Refresh token is not valid."
    REFRESH_TOKEN_REQUIRED = "Refresh token is required either in the body or cookie."

    USERNAME_OR_EMAIL_ALREADY_EXISTS = "User with this username or email already exists"
    USER_NOT_FOUND = "User not found"

    USERNAME_AND_EMAIL_BOTH_CANNOT_BE_NULL = "Username and email cannot be null"

    TOKEN_NOT_FOUND = "Token not found"
    SESSION_NOT_FOUND = "Session not found"
