"""
Custom Permission Classes for GramSathi
========================================
Role-based access control: restrict admin-only endpoints.
"""
from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """
    Allow access only to admin/staff users.
    Used for: status updates, audit log viewing, application listing.
    """
    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )
