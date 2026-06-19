"""
Application Service Layer
=========================
All business logic for applications lives here.
Views → Services → Models (thin controller pattern).
"""
from .models import Application
from users.models import Villager


def get_application_by_tracking_id(tracking_id):
    """Look up an application by its public tracking ID."""
    try:
        return Application.objects.select_related('villager', 'scheme').get(
            tracking_id=tracking_id
        )
    except Application.DoesNotExist:
        return None


def get_applications_by_phone(phone):
    """Look up all applications for a given phone number."""
    return Application.objects.select_related('villager', 'scheme').filter(
        villager__phone=phone
    )


def update_application_status(application, new_status, remarks="", admin_user=None):
    """
    Update application status. Called by views after permission checks.
    The signal will automatically create an audit log if status changes.
    """
    old_status = application.status

    # Store old_status on the instance so the signal can access it
    application._old_status = old_status
    application._admin_user = admin_user

    application.status = new_status
    if remarks:
        application.remarks = remarks
    application.save()

    return application, old_status


def get_all_applications(status_filter=None, search=None):
    """
    Get all applications with optional filtering and search.
    Used by admin dashboard.
    """
    qs = Application.objects.select_related('villager', 'scheme').all()

    if status_filter and status_filter in ['Pending', 'Approved', 'Rejected']:
        qs = qs.filter(status=status_filter)

    if search:
        qs = qs.filter(
            models_Q(villager__name__icontains=search) |
            models_Q(villager__phone__icontains=search) |
            models_Q(tracking_id__icontains=search)
        )

    return qs


# Import Q for search queries
from django.db.models import Q as models_Q
