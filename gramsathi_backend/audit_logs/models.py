"""
AuditLog Model
==============
Immutable audit trail: records every status change for transparency.
No update() or delete() allowed — enforced by custom manager.
"""
from django.db import models
from applications.models import Application


class AuditLogManager(models.Manager):
    """Custom manager that prevents updates and deletes (immutable logs)."""

    def update(self, *args, **kwargs):
        raise PermissionError("Audit logs are immutable and cannot be updated.")

    def delete(self, *args, **kwargs):
        raise PermissionError("Audit logs are immutable and cannot be deleted.")


class AuditLog(models.Model):
    """
    Immutable record of every application status change.
    Stores old/new status, admin who made the change, and timestamp.
    """
    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='audit_logs',
        help_text="The application this log entry refers to"
    )
    admin_user = models.CharField(
        max_length=200,
        help_text="Username of admin who performed the action"
    )
    action = models.CharField(
        max_length=500,
        help_text="Description of the action performed"
    )
    old_status = models.CharField(
        max_length=10,
        blank=True,
        default="",
        help_text="Status before the change"
    )
    new_status = models.CharField(
        max_length=10,
        help_text="Status after the change"
    )
    timestamp = models.DateTimeField(auto_now_add=True)

    # Use custom manager to enforce immutability
    objects = AuditLogManager()

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']

    def save(self, *args, **kwargs):
        """Only allow saving new records, not updating existing ones."""
        if self.pk:
            raise PermissionError("Audit logs are immutable and cannot be modified.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """Prevent deletion of audit logs."""
        raise PermissionError("Audit logs are immutable and cannot be deleted.")

    def __str__(self):
        return f"[{self.timestamp}] {self.action} by {self.admin_user}"
