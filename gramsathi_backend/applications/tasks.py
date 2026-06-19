from celery import shared_task
from applications.models import Application
from users.models import Villager
from audit_logs.services import create_audit_log
from notifications.services import send_notification

@shared_task
def async_create_audit_log(application_id, action, old_status, new_status, admin_user):
    try:
        application = Application.objects.get(pk=application_id)
        create_audit_log(
            application=application,
            action=action,
            old_status=old_status,
            new_status=new_status,
            admin_user=admin_user,
        )
    except Application.DoesNotExist:
        pass

@shared_task
def async_send_notification(villager_id, message):
    try:
        villager = Villager.objects.get(pk=villager_id)
        send_notification(
            villager=villager,
            message=message,
        )
    except Villager.DoesNotExist:
        pass
