"""Notification views."""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from gramsathi.permissions import IsAdminUser
from gramsathi.utils import success_response, error_response
from .models import Notification
from .serializers import NotificationSerializer
from users.models import Villager


@api_view(['GET'])
@permission_classes([AllowAny])
def list_notifications_by_phone(request, phone):
    """
    GET /api/notifications/<phone>/
    Public — villager views their notification history.
    """
    notifications = Notification.objects.select_related('recipient').filter(
        recipient__phone=phone
    )[:50]

    serializer = NotificationSerializer(notifications, many=True)
    return success_response(
        data=serializer.data,
        message=f"Retrieved {len(serializer.data)} notifications."
    )


@api_view(['GET'])
@permission_classes([IsAdminUser])
def list_all_notifications(request):
    """
    GET /api/admin/notifications/
    Admin-only — view all notifications sent.
    """
    notifications = Notification.objects.select_related('recipient').all()[:100]
    serializer = NotificationSerializer(notifications, many=True)
    return success_response(
        data=serializer.data,
        message=f"Retrieved {len(serializer.data)} notifications."
    )


@api_view(['PUT'])
@permission_classes([AllowAny])
def mark_notification_read(request, pk):
    """
    PUT /api/notifications/<id>/read/
    Mark a single notification as read.
    """
    try:
        notification = Notification.objects.get(pk=pk)
    except Notification.DoesNotExist:
        return error_response(
            message="Notification not found.",
            status_code=404,
        )

    notification.is_read = True
    notification.save()
    return success_response(
        data={"id": notification.id, "is_read": True},
        message="Notification marked as read."
    )


@api_view(['GET'])
@permission_classes([AllowAny])
def unread_count(request, phone):
    """
    GET /api/notifications/<phone>/unread-count/
    Returns the count of unread notifications for a villager.
    """
    count = Notification.objects.filter(
        recipient__phone=phone,
        is_read=False,
    ).count()

    return success_response(
        data={"phone": phone, "unread_count": count},
        message=f"{count} unread notification(s)."
    )
