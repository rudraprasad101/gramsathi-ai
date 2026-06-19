"""
Application Signals
===================
Listens for Application saves and:
1. Creates an AuditLog ONLY when status changes (not on every save)
2. Creates a Notification record for the villager
3. Prints simulated SMS/WhatsApp message to console
"""
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Application


@receiver(pre_save, sender=Application)
def capture_old_status(sender, instance, **kwargs):
    """
    Before saving, capture the old status so we can detect changes.
    For new objects (no PK yet), old_status is None.
    """
    if instance.pk:
        try:
            old = Application.objects.get(pk=instance.pk)
            instance._old_status = old.status
        except Application.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None


@receiver(post_save, sender=Application)
def on_application_save(sender, instance, created, **kwargs):
    """
    After saving, if status changed → create audit log + notification.
    On creation → create initial audit log.
    """
    # Import tasks here to avoid circular imports
    from .tasks import async_create_audit_log, async_send_notification

    old_status = getattr(instance, '_old_status', None)
    admin_user = getattr(instance, '_admin_user', None)

    if created:
        # New application created
        async_create_audit_log.delay(
            application_id=instance.pk,
            action="Application Created",
            old_status="",
            new_status=instance.status,
            admin_user=admin_user or "System",
        )
        async_send_notification.delay(
            villager_id=instance.villager.pk,
            message=f"Your application {instance.tracking_id} for {instance.scheme.name} has been submitted. Status: {instance.status}",
        )

    elif old_status and old_status != instance.status:
        # Status changed → log it
        async_create_audit_log.delay(
            application_id=instance.pk,
            action=f"Status changed: {old_status} → {instance.status}",
            old_status=old_status,
            new_status=instance.status,
            admin_user=admin_user or "Unknown",
        )
        async_send_notification.delay(
            villager_id=instance.villager.pk,
            message=f"Application {instance.tracking_id} status updated: {old_status} → {instance.status}. Remarks: {instance.remarks}",
        )
