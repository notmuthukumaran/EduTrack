"""Regression tests for GPS + rotating QR attendance, using synthetic data only."""
import time
from datetime import date, datetime, time as clock_time
from decimal import Decimal
from unittest.mock import patch
from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from attendance.models import Attendance, InstituteLocation
from attendance.qr_utils import generate_qr_token, get_qr_interval, verify_qr_token, generate_qr_image
from attendance.utils import verify_gps
from api.attendance_serializers import GPSVerificationSerializer
from institute_settings.models import InstituteSettings
from students.models import Student

User = get_user_model()


class AttendanceQrTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username='qr_admin', role='admin')
        cls.user = User.objects.create_user(username='qr_student', role='student')
        cls.student = Student.objects.create(
            user=cls.user, student_id='QR-ST-001', phone='9000000000',
            date_of_birth=date(2003, 1, 1), gender='other',
            address='Test address', qualification='Test qualification',
            joining_date=timezone.localdate(), status='active',
        )
        InstituteLocation.objects.create(
            institute_name='Test institute', latitude=Decimal('13.000000'),
            longitude=Decimal('80.000000'), radius=100, is_active=True,
        )
        cls.config = InstituteSettings.get_settings()
        cls.config.check_in_method = 'gps_qr'
        cls.config.check_out_method = 'gps_qr'
        cls.config.qr_refresh_interval = 120
        cls.config.save()

    def setUp(self):
        self.client = APIClient()
        self.client.force_login(self.user, backend='django.contrib.auth.backends.ModelBackend')
        User.objects.filter(pk=self.user.pk).update(active_session_key=self.client.session.session_key)
        self.gps = {'latitude': '13.000000', 'longitude': '80.000000', 'accuracy': 10}

    def post(self, action, **fields):
        return self.client.post(reverse('api_attendance_' + action), {**self.gps, **fields}, format='json')

    def test_qr_check_in_and_out_and_duplicate_protection(self):
        self.assertEqual(self.post('check_in', qr_token=generate_qr_token()).status_code, 201)
        self.assertEqual(self.post('check_in', qr_token=generate_qr_token()).status_code, 409)
        self.assertEqual(self.post('check_out').status_code, 400)
        self.assertEqual(self.post('check_out', qr_token=generate_qr_token()).status_code, 200)
        self.assertEqual(self.post('check_out', qr_token=generate_qr_token()).status_code, 409)
        self.assertEqual(Attendance.objects.filter(student=self.student).count(), 1)

    def test_missing_qr_rejected(self):
        self.assertEqual(self.post('check_in').status_code, 400)
        self.assertFalse(Attendance.objects.exists())

    def test_tampered_qr_rejected(self):
        token = generate_qr_token()
        self.assertEqual(self.post('check_in', qr_token=token + 'a').status_code, 400)
        self.assertFalse(Attendance.objects.exists())

    def test_expired_qr_rejected(self):
        token = generate_qr_token(now=time.time() - get_qr_interval())
        self.assertEqual(self.post('check_in', qr_token=token).status_code, 400)
        self.assertFalse(Attendance.objects.exists())

    def test_qr_does_not_bypass_gps(self):
        response = self.post('check_in', qr_token=generate_qr_token(), latitude='14.000000')
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Attendance.objects.exists())

    def test_gps_only_check_in_does_not_require_qr(self):
        self.config.check_in_method = 'gps'
        self.config.save()
        self.assertEqual(self.post('check_in').status_code, 201)

    def test_configurable_accuracy_between_50_and_100(self):
        self.config.gps_accuracy_limit = 75
        self.config.check_in_method = 'gps'
        self.config.save()
        self.assertEqual(self.post('check_in', accuracy=80).status_code, 400)
        self.assertEqual(self.post('check_in', accuracy=70).status_code, 201)

    def test_lunch_remains_gps_only(self):
        today = timezone.localdate()
        tz = timezone.get_current_timezone()
        checked_in = timezone.make_aware(datetime.combine(today, clock_time(10)), tz)
        lunch_time = timezone.make_aware(datetime.combine(today, clock_time(13, 30)), tz)
        Attendance.objects.create(student=self.student, date=today, check_in=checked_in)
        with patch('api.attendance_views.timezone.localtime', return_value=lunch_time):
            self.assertEqual(self.post('lunch_out').status_code, 200)
            self.assertEqual(self.post('lunch_return').status_code, 200)

    def test_student_cannot_generate_admin_qr(self):
        self.assertEqual(self.client.get(reverse('api_attendance_qr')).status_code, 403)

    def test_admin_can_generate_qr_image(self):
        admin = APIClient()
        admin.force_login(self.admin, backend='django.contrib.auth.backends.ModelBackend')
        response = admin.get(reverse('api_attendance_qr'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['image'])
        self.assertGreaterEqual(response.data['remaining_seconds'], 0)
        self.assertNotIn('token', response.data)


# These pure tests do not require a running PostgreSQL server. They complement,
# rather than replace, the database-backed endpoint tests above.
class AttendanceQrUnitTests(SimpleTestCase):
    def setUp(self):
        interval = patch('attendance.qr_utils.get_qr_interval', return_value=30)
        location = patch('attendance.qr_utils.InstituteLocation.objects.filter')
        self.addCleanup(interval.stop)
        self.addCleanup(location.stop)
        self.interval = interval.start()
        self.location = location.start()
        self.location.return_value.first.return_value = SimpleNamespace(id=1)
        self.location.return_value.exists.return_value = True

    def test_valid_signature_and_current_slot(self):
        token = generate_qr_token()
        self.assertTrue(verify_qr_token(token)[0])

    def test_rejects_modified_signature(self):
        self.assertFalse(verify_qr_token(generate_qr_token() + 'a')[0])

    def test_rejects_previous_slot(self):
        token = generate_qr_token(now=time.time() - 60)
        self.assertFalse(verify_qr_token(token)[0])

    def test_rejects_inactive_institute(self):
        self.location.return_value.exists.return_value = False
        self.assertFalse(verify_qr_token(generate_qr_token())[0])

    def test_rejects_changed_interval(self):
        token = generate_qr_token(interval=60)
        self.assertFalse(verify_qr_token(token)[0])

    def test_qr_png_output(self):
        import base64
        self.assertTrue(base64.b64decode(generate_qr_image(generate_qr_token())).startswith(b'\x89PNG\r\n\x1a\n'))

    def test_accuracy_serializer_accepts_configurable_range(self):
        serializer = GPSVerificationSerializer(data={'latitude': 13, 'longitude': 80, 'accuracy': 75})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer = GPSVerificationSerializer(data={'latitude': 13, 'longitude': 80, 'accuracy': 101})
        self.assertFalse(serializer.is_valid())

    def test_accuracy_limit_applied_server_side(self):
        with patch('attendance.utils.InstituteSettings.get_settings', return_value=SimpleNamespace(gps_accuracy_limit=75)), patch('attendance.utils.verify_location', return_value=(True, 'OK')):
            self.assertTrue(verify_gps(13, 80, 70)[0])
            self.assertFalse(verify_gps(13, 80, 80)[0])

    def test_malformed_qr_values_rejected(self):
        for value in (None, '', 'https://example.com', 'x' * 2049):
            with self.subTest(value=value):
                self.assertFalse(verify_qr_token(value)[0])
