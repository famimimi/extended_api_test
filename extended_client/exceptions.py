"""Custom exceptions for Extended DEX API."""


class ExtendedAPIException(Exception):
    """Base exception for Extended API errors."""
    
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(self.message)


class ExtendedAPIError(ExtendedAPIException):
    """API returned an error response."""
    pass


class ExtendedAuthenticationError(ExtendedAPIException):
    """Authentication failed."""
    pass


class ExtendedRateLimitError(ExtendedAPIException):
    """Rate limit exceeded."""
    pass


class ExtendedValidationError(ExtendedAPIException):
    """Request validation failed."""
    pass


class ExtendedOrderError(ExtendedAPIException):
    """Order operation failed."""
    pass


class ExtendedWebSocketError(ExtendedAPIException):
    """WebSocket error."""
    pass
