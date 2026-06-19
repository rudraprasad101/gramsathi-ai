"""
Notification Model
==================
Persists all notifications sent to villagers.
Simulates SMS/WhatsApp — logs to DB + console instead of real API.
"""
from django.db import models
from users.models import Villager


class Notification(models.Model):
    """A notification record sent to a villager."""

    class Channel(models.TextChoices):
        SMS = 'SMS', 'SMS'
        WHATSAPP = 'WhatsApp', 'WhatsApp'
        IN_APP = 'InApp', 'In-App'

    recipient = models.ForeignKey(
        Villager,
        on_delete=models.CASCADE,
        related_name='notifications',
        help_text="The villager who received this notification"
    )
    message = models.TextField(help_text="Notification content")
    channel = models.CharField(
        max_length=10,
        choices=Channel.choices,
        default=Channel.SMS,
        help_text="Delivery channel (simulated)"
    )
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.channel}] → {self.recipient.name}: {self.message[:50]}..."
