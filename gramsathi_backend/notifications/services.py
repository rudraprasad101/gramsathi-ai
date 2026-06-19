"""
Notification Service Layer
==========================
Handles notification creation and simulated delivery.
Called by Application signals on status change.
"""
from .models import Notification


def send_notification(villager, message, channel="SMS"):
    """
    Create a notification record and simulate sending.
    In production, this would call an actual SMS/WhatsApp API.
    """
    notification = Notification.objects.create(
        recipient=villager,
        message=message,
        channel=channel,
    )

    # Simulate SMS/WhatsApp delivery
    print(f"📱 NOTIFICATION [{channel}] → {villager.name} ({villager.phone}):")
    print(f"   {message}")
    print(f"   ✅ Delivered (simulated)")

    return notification


def get_notifications_for_villager(villager):
    """Get all notifications for a specific villager."""
    return Notification.objects.filter(recipient=villager)
