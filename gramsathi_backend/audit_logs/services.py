"""
AuditLog Service Layer
======================
Called by the Application signal when status changes.
"""
from .models import AuditLog


def create_audit_log(application, action, old_status, new_status, admin_user="System"):
    """
    Create an immutable audit log entry.
    Called by applications/signals.py ONLY when status actually changes.
    """
    log = AuditLog(
        application=application,
        admin_user=admin_user,
        action=action,
        old_status=old_status,
        new_status=new_status,
    )
    log.save()
    print(f"📋 AUDIT LOG: {action} | by {admin_user} | {old_status} → {new_status}")
    return log


def get_audit_logs_for_application(application_id):
    """Get all audit logs for a specific application."""
    return AuditLog.objects.filter(application_id=application_id)
