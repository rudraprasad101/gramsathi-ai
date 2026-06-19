"""
Users Service Layer
===================
Business logic for villager operations.
Views call services → services call models.
"""
import hashlib
from .models import Villager


def create_villager(name, phone, hashed_aadhaar, village=""):
    """
    Create a new villager record.
    Aadhaar should already be hashed by the serializer.
    """
    return Villager.objects.create(
        name=name,
        phone=phone,
        hashed_aadhaar=hashed_aadhaar,
        village=village,
    )


def get_villager_by_phone(phone):
    """Look up a villager by phone number."""
    return Villager.objects.filter(phone=phone).first()


def get_or_create_villager(name, phone, hashed_aadhaar, village=""):
    """
    Get existing villager by hashed Aadhaar, or create a new one.
    Returns (villager, created) tuple.
    """
    villager, created = Villager.objects.get_or_create(
        hashed_aadhaar=hashed_aadhaar,
        defaults={
            'name': name,
            'phone': phone,
            'village': village,
        }
    )
    return villager, created
