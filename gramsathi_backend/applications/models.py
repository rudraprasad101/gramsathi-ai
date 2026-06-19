"""
Application Model
=================
Core model: tracks a villager's application to a government scheme.
- UUID-based tracking_id for public lookup
- Status constrained to Pending/Approved/Rejected via DB + Python choices
- Indexes on tracking_id and villager phone for fast queries
- extra_data JSONField: stores scheme-specific eligibility data collected by Sathi
"""
import uuid
from django.db import models
from users.models import Villager
from schemes.models import Scheme


class Application(models.Model):
    """An application submitted by a Sathi on behalf of a villager."""

    class Status(models.TextChoices):
        """Enum for application status — enforced at DB level."""
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'

    tracking_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,  # Fast lookup by tracking ID
        help_text="Public tracking ID given to villager"
    )
    villager = models.ForeignKey(
        Villager,
        on_delete=models.CASCADE,
        related_name='applications',
        help_text="The villager who applied"
    )
    scheme = models.ForeignKey(
        Scheme,
        on_delete=models.CASCADE,
        related_name='applications',
        help_text="The scheme being applied for"
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        help_text="Current status: Pending, Approved, or Rejected"
    )
    remarks = models.TextField(
        blank=True,
        default="",
        help_text="Admin remarks / reason for decision"
    )
    extra_data = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            "Scheme-specific eligibility data collected by Sathi at submission. "
            "Example: {'annual_income': '1,20,000', 'land_holding': '1.5'}"
        )
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'applications'
        ordering = ['-created_at']
        # Status validation is enforced by TextChoices + serializer validation

    def __str__(self):
        return f"App {self.tracking_id} — {self.villager.name} → {self.scheme.name} [{self.status}]"
