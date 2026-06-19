"""
Scheme Model
============
Government schemes that villagers can apply for.
"""
from django.db import models


class Scheme(models.Model):
    """A government welfare scheme available for application."""

    name = models.CharField(max_length=300, help_text="Scheme name")
    description = models.TextField(
        blank=True,
        default="",
        help_text="Detailed description of the scheme"
    )
    eligibility = models.TextField(
        blank=True,
        default="",
        help_text="Who is eligible for this scheme"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether the scheme is currently accepting applications"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'schemes'
        ordering = ['name']

    def __str__(self):
        return self.name
