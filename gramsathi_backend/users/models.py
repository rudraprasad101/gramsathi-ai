"""
Villager Model
==============
Represents a rural citizen who applies for government schemes.
Aadhaar is stored as a SHA-256 hash for privacy — hashing is done
at the serializer level, NOT in save(), to prevent double-hashing.
"""
from django.db import models


class Villager(models.Model):
    """A villager/citizen who can apply for government schemes."""

    name = models.CharField(
        max_length=200,
        help_text="Full name of the villager"
    )
    phone = models.CharField(
        max_length=10,
        db_index=True,  # Indexed for fast lookup by phone
        help_text="10-digit Indian mobile number"
    )
    hashed_aadhaar = models.CharField(
        max_length=64,
        unique=True,  # Each Aadhaar maps to one villager
        help_text="SHA-256 hash of 12-digit Aadhaar number"
    )
    village = models.CharField(
        max_length=200,
        default="",
        blank=True,
        help_text="Name of the village"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'villagers'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.phone})"
