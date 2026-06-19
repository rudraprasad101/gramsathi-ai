"""
GramSathi — Comprehensive API Tests
====================================
Tests for:
- Valid/invalid application submission (phone, Aadhaar validation)
- Unauthorized admin access attempts
- Audit log creation only on status change
- Double-hash prevention
- Status tracking
"""
import hashlib
from django.test import TestCase, override_settings
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status

from users.models import Villager
from schemes.models import Scheme
from applications.models import Application
from audit_logs.models import AuditLog
from notifications.models import Notification


# Disable throttling during tests
@override_settings(
    REST_FRAMEWORK={
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }
)
class ApplicationAPITests(TestCase):
    """Tests for the /api/apply/ endpoint."""

    def setUp(self):
        """Create test fixtures."""
        self.client = APIClient()
        self.scheme = Scheme.objects.create(
            name="PM Awas Yojana",
            description="Housing scheme",
            is_active=True,
        )

    def test_valid_application_submission(self):
        """Test that a valid application is created successfully."""
        response = self.client.post('/api/apply/', {
            'name': 'Ramesh Kumar',
            'phone': '9876543210',
            'aadhaar': '123456789012',
            'village': 'Sundarpur',
            'scheme_id': self.scheme.id,
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['status'], 'success')
        self.assertIn('tracking_id', response.data['data'])

        # Verify villager was created with hashed Aadhaar
        villager = Villager.objects.first()
        expected_hash = hashlib.sha256('123456789012'.encode()).hexdigest()
        self.assertEqual(villager.hashed_aadhaar, expected_hash)

    def test_invalid_phone_number(self):
        """Test that invalid phone numbers are rejected."""
        response = self.client.post('/api/apply/', {
            'name': 'Test User',
            'phone': '1234',  # Invalid: not 10 digits
            'aadhaar': '123456789012',
            'scheme_id': self.scheme.id,
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_aadhaar_length(self):
        """Test that non-12-digit Aadhaar is rejected."""
        response = self.client.post('/api/apply/', {
            'name': 'Test User',
            'phone': '9876543210',
            'aadhaar': '12345',  # Invalid: not 12 digits
            'scheme_id': self.scheme.id,
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_scheme_id(self):
        """Test that a non-existent scheme is rejected."""
        response = self.client.post('/api/apply/', {
            'name': 'Test User',
            'phone': '9876543210',
            'aadhaar': '123456789012',
            'scheme_id': 9999,  # Non-existent
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_double_hash_prevention(self):
        """Test that already-hashed Aadhaar is not re-hashed."""
        already_hashed = hashlib.sha256('123456789012'.encode()).hexdigest()
        response = self.client.post('/api/apply/', {
            'name': 'Test User',
            'phone': '9876543210',
            'aadhaar': already_hashed,  # Already a SHA-256 hash
            'scheme_id': self.scheme.id,
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        villager = Villager.objects.first()
        self.assertEqual(villager.hashed_aadhaar, already_hashed)


@override_settings(
    REST_FRAMEWORK={
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }
)
class StatusTrackingTests(TestCase):
    """Tests for status tracking endpoints."""

    def setUp(self):
        self.client = APIClient()
        self.scheme = Scheme.objects.create(name="Test Scheme", is_active=True)
        # Create application via API
        response = self.client.post('/api/apply/', {
            'name': 'Sita Kumari',
            'phone': '8765432109',
            'aadhaar': '111122223333',
            'scheme_id': self.scheme.id,
        })
        self.tracking_id = response.data['data']['tracking_id']

    def test_track_by_id(self):
        """Test tracking an application by tracking ID."""
        response = self.client.get(f'/api/status/{self.tracking_id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['status'], 'Pending')

    def test_track_by_phone(self):
        """Test tracking applications by phone number."""
        response = self.client.get('/api/status/phone/8765432109/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_track_invalid_id(self):
        """Test tracking with non-existent ID returns 404."""
        response = self.client.get('/api/status/00000000-0000-0000-0000-000000000000/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


@override_settings(
    REST_FRAMEWORK={
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }
)
class AdminAccessTests(TestCase):
    """Tests for admin-only endpoint protection (RBAC)."""

    def setUp(self):
        self.client = APIClient()
        # Create admin user
        self.admin = User.objects.create_user(
            username='admin', password='admin123', is_staff=True
        )
        # Create regular user
        self.regular = User.objects.create_user(
            username='regular', password='pass123', is_staff=False
        )
        # Create test data
        self.scheme = Scheme.objects.create(name="Test", is_active=True)
        villager = Villager.objects.create(
            name="Test", phone="9999999999", hashed_aadhaar="a" * 64
        )
        self.application = Application.objects.create(
            villager=villager, scheme=self.scheme
        )

    def test_unauthorized_status_update(self):
        """Test that unauthenticated users cannot update status."""
        response = self.client.put(
            f'/api/admin/update-status/{self.application.id}/',
            {'status': 'Approved'}
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_admin_status_update(self):
        """Test that non-admin users cannot update status."""
        self.client.force_authenticate(user=self.regular)
        response = self.client.put(
            f'/api/admin/update-status/{self.application.id}/',
            {'status': 'Approved'}
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_status_update(self):
        """Test that admin can update status."""
        self.client.force_authenticate(user=self.admin)
        response = self.client.put(
            f'/api/admin/update-status/{self.application.id}/',
            {'status': 'Approved', 'remarks': 'All documents verified'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['new_status'], 'Approved')

    def test_unauthorized_audit_log_access(self):
        """Test that unauthenticated users cannot view audit logs."""
        response = self.client.get('/api/admin/audit-logs/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


@override_settings(
    REST_FRAMEWORK={
        'DEFAULT_THROTTLE_CLASSES': [],
        'DEFAULT_THROTTLE_RATES': {},
    }
)
class AuditLogTests(TestCase):
    """Tests for audit log creation logic."""

    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            username='admin', password='admin123', is_staff=True
        )
        self.scheme = Scheme.objects.create(name="Test", is_active=True)
        villager = Villager.objects.create(
            name="Test", phone="9999999999", hashed_aadhaar="b" * 64
        )
        self.application = Application.objects.create(
            villager=villager, scheme=self.scheme
        )

    def test_audit_log_created_on_creation(self):
        """Test that an audit log is created when application is first submitted."""
        logs = AuditLog.objects.filter(application=self.application)
        self.assertEqual(logs.count(), 1)
        self.assertIn("Created", logs.first().action)

    def test_audit_log_created_on_status_change(self):
        """Test that audit log is created when status changes."""
        self.client.force_authenticate(user=self.admin)
        self.client.put(
            f'/api/admin/update-status/{self.application.id}/',
            {'status': 'Approved'}
        )
        logs = AuditLog.objects.filter(application=self.application)
        self.assertEqual(logs.count(), 2)  # Creation + status change

    def test_no_audit_log_on_remarks_only_update(self):
        """Test that audit log is NOT created when only remarks change (no status change)."""
        initial_count = AuditLog.objects.count()
        # Update remarks without changing status
        self.application.remarks = "Updated remarks"
        self.application.save()
        self.assertEqual(AuditLog.objects.count(), initial_count)

    def test_notification_created_on_status_change(self):
        """Test that a notification is created on status change."""
        self.client.force_authenticate(user=self.admin)
        self.client.put(
            f'/api/admin/update-status/{self.application.id}/',
            {'status': 'Rejected', 'remarks': 'Documents missing'}
        )
        notifications = Notification.objects.filter(
            recipient=self.application.villager
        )
        self.assertTrue(notifications.exists())
