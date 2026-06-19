from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Read serializer for notification records."""
    recipient_name = serializers.CharField(source='recipient.name', read_only=True)
    recipient_phone = serializers.CharField(source='recipient.phone', read_only=True)

    class Meta:
        model = Notification
        fields = [
            'id', 'recipient_name', 'recipient_phone',
            'message', 'channel', 'is_read', 'timestamp'
        ]
