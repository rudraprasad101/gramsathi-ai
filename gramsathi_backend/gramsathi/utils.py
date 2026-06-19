"""
GramSathi — Custom Exception Handler & Standardized Response Utilities
======================================================================
All API responses follow the format:
  { "status": "success" | "error", "data": {...}, "message": "..." }
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def success_response(data=None, message="Success", status_code=status.HTTP_200_OK):
    """Build a standardized success response."""
    return Response({
        "status": "success",
        "data": data or {},
        "message": message,
    }, status=status_code)


def error_response(message="An error occurred", errors=None, status_code=status.HTTP_400_BAD_REQUEST):
    """Build a standardized error response."""
    return Response({
        "status": "error",
        "data": errors or {},
        "message": message,
    }, status=status_code)


def custom_exception_handler(exc, context):
    """
    Override DRF's default exception handler to return our standard format.
    Catches validation errors, auth errors, 404s, throttling, etc.
    """
    response = exception_handler(exc, context)

    if response is not None:
        # Map DRF status codes to user-friendly messages
        messages = {
            400: "Invalid request. Please check your input.",
            401: "Authentication required. Please log in.",
            403: "You do not have permission to perform this action.",
            404: "The requested resource was not found.",
            405: "This HTTP method is not allowed.",
            429: "Too many requests. Please slow down.",
        }
        msg = messages.get(response.status_code, "An error occurred.")

        # If it's a validation error, keep the detailed field errors
        if response.status_code == 400 and isinstance(response.data, dict):
            error_data = response.data
        else:
            error_data = {"detail": response.data} if response.data else {}

        response.data = {
            "status": "error",
            "data": error_data,
            "message": msg,
        }

    return response
