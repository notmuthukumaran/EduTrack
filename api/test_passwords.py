from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from accounts.models import (
    PasswordAuditLog,
    PasswordVerificationAttempt,
)

from students.models import Student


User = get_user_model()


class PasswordSecurityTests(TestCase):

    PASSWORD = 'EduTrack-Test@2026!'

    NEW_PASSWORD = 'SecurePortal@2027!'

    TEMP_PASSWORD = 'TemporaryAccess@2027!'


    @classmethod
    def setUpTestData(cls):

        cls.admin = User.objects.create_user(

            username='password_admin',

            password=cls.PASSWORD,

            role='admin',

        )

        cls.student_user = User.objects.create_user(

            username='password_student',

            password=cls.PASSWORD,

            role='student',

        )

        cls.trainer = User.objects.create_user(

            username='password_trainer',

            password=cls.PASSWORD,

            role='trainer',

        )

        cls.student = Student.objects.create(

            user=cls.student_user,

            student_id='PWD001',

            phone='9876543210',

            date_of_birth=date(2004, 1, 1),

            gender='male',

            address='Test Address',

            qualification='B.Tech',

            joining_date=timezone.localdate(),

            status='active',

        )


    def login_as(self, user, password=None, client=None):

        if client is None:

            client = self.client

        return client.post(

            reverse('api_login'),

            {

                'username': user.username,

                'password': password or self.PASSWORD,

            },

            content_type='application/json'

        )


    def change_password(
        self,
        current_password=None,
        new_password=None,
        confirm_password=None
    ):

        new_password = new_password or self.NEW_PASSWORD

        return self.client.post(

            reverse('api_change_password'),

            {

                'current_password': (
                    current_password or self.PASSWORD
                ),

                'new_password': new_password,

                'confirm_password': (
                    confirm_password or new_password
                ),

            },

            content_type='application/json'

        )


    def reset_student_password(self, admin_password=None):

        return self.client.post(

            reverse(
                'api_reset_student_password',
                kwargs={'id': self.student.id}
            ),

            {

                'admin_password': (
                    admin_password or self.PASSWORD
                ),

                'new_password': self.TEMP_PASSWORD,

                'confirm_password': self.TEMP_PASSWORD,

            },

            content_type='application/json'

        )


    # Test 1: Anonymous password change blocked

    def test_anonymous_password_change(self):

        response = self.change_password()

        self.assertIn(response.status_code, [401, 403])


    # Test 2: Successful password change

    def test_successful_password_change(self):

        self.login_as(self.admin)

        response = self.change_password()

        self.assertEqual(response.status_code, 200)

        self.admin.refresh_from_db()

        self.assertTrue(
            self.admin.check_password(self.NEW_PASSWORD)
        )

        self.assertFalse(
            self.admin.check_password(self.PASSWORD)
        )


    # Test 3: Incorrect current password

    def test_incorrect_current_password(self):

        self.login_as(self.admin)

        response = self.change_password(
            current_password='WrongPassword!'
        )

        self.assertEqual(response.status_code, 400)

        self.admin.refresh_from_db()

        self.assertTrue(
            self.admin.check_password(self.PASSWORD)
        )


    # Test 4: Password confirmation mismatch

    def test_password_confirmation_mismatch(self):

        self.login_as(self.admin)

        response = self.change_password(
            confirm_password='DifferentPassword!'
        )

        self.assertEqual(response.status_code, 400)


    # Test 5: Weak password rejected

    def test_weak_password_rejected(self):

        self.login_as(self.admin)

        response = self.change_password(
            new_password='123456'
        )

        self.assertEqual(response.status_code, 400)


    # Test 6: Current password reuse rejected

    def test_same_password_rejected(self):

        self.login_as(self.admin)

        response = self.change_password(
            new_password=self.PASSWORD
        )

        self.assertEqual(response.status_code, 400)


    # Test 7: Student cannot reset passwords

    def test_student_reset_permission_denied(self):

        self.login_as(self.student_user)

        response = self.reset_student_password()

        self.assertEqual(response.status_code, 403)


    # Test 8: Trainer cannot reset passwords

    def test_trainer_reset_permission_denied(self):

        self.login_as(self.trainer)

        response = self.reset_student_password()

        self.assertEqual(response.status_code, 403)


    # Test 9: Admin can reset student password

    def test_admin_reset_student_password(self):

        self.login_as(self.admin)

        response = self.reset_student_password()

        self.assertEqual(response.status_code, 200)

        self.student_user.refresh_from_db()

        self.assertTrue(
            self.student_user.check_password(
                self.TEMP_PASSWORD
            )
        )

        self.assertTrue(
            self.student_user.must_change_password
        )

        self.assertIsNone(
            self.student_user.active_session_key
        )


    # Test 10: Incorrect admin password rejected

    def test_incorrect_admin_password(self):

        self.login_as(self.admin)

        response = self.reset_student_password(
            admin_password='IncorrectAdminPassword!'
        )

        self.assertEqual(response.status_code, 400)

        self.student_user.refresh_from_db()

        self.assertTrue(
            self.student_user.check_password(self.PASSWORD)
        )


    # Test 11: Mandatory password change enforced

    def test_mandatory_password_change(self):

        self.login_as(self.admin)

        self.reset_student_password()

        response = self.login_as(
            self.student_user,
            password=self.TEMP_PASSWORD
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            reverse('api_student_profile')
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(

            response.json()['code'],

            'password_change_required'

        )


    # Test 12: Mandatory password change completed

    def test_complete_mandatory_password_change(self):

        self.login_as(self.admin)

        self.reset_student_password()

        self.login_as(
            self.student_user,
            password=self.TEMP_PASSWORD
        )

        response = self.change_password(
            current_password=self.TEMP_PASSWORD
        )

        self.assertEqual(response.status_code, 200)

        self.student_user.refresh_from_db()

        self.assertFalse(
            self.student_user.must_change_password
        )

        response = self.login_as(
            self.student_user,
            password=self.NEW_PASSWORD
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            reverse('api_student_profile')
        )

        self.assertEqual(response.status_code, 200)


    # Test 13: Previous student session invalidated

    def test_reset_invalidates_old_session(self):

        student_client = Client()

        self.login_as(
            self.student_user,
            client=student_client
        )

        self.login_as(self.admin)

        self.reset_student_password()

        response = student_client.get(
            reverse('api_current_user')
        )

        self.assertIn(response.status_code, [401, 403])


    # Test 14: Password change audit history

    def test_password_change_audit(self):

        self.login_as(self.admin)

        self.change_password()

        self.assertTrue(

            PasswordAuditLog.objects.filter(

                user=self.admin,

                performed_by=self.admin,

                action='changed',

            ).exists()

        )


    # Test 15: Password reset audit history

    def test_password_reset_audit(self):

        self.login_as(self.admin)

        self.reset_student_password()

        self.assertTrue(

            PasswordAuditLog.objects.filter(

                user=self.student_user,

                performed_by=self.admin,

                action='reset',

            ).exists()

        )


    # Test 16: Password verification rate limiting

    def test_password_verification_rate_limit(self):

        self.login_as(self.admin)

        for _ in range(4):

            response = self.change_password(
                current_password='WrongPassword!'
            )

            self.assertEqual(response.status_code, 400)

        response = self.change_password(
            current_password='WrongPassword!'
        )

        self.assertEqual(response.status_code, 429)

        response = self.change_password()

        self.assertEqual(response.status_code, 429)


    # Test 17: Expired lock allows password change

    def test_password_lock_expiration(self):

        self.login_as(self.admin)

        PasswordVerificationAttempt.objects.create(

            user=self.admin,

            action='change',

            failed_attempts=5,

            first_failed_at=(
                timezone.now() - timedelta(minutes=31)
            ),

            locked_until=(
                timezone.now() - timedelta(minutes=1)
            ),

        )

        response = self.change_password()

        self.assertEqual(response.status_code, 200)


    # Test 18: Admin reset verification rate limiting

    def test_admin_reset_rate_limit(self):

        self.login_as(self.admin)

        for _ in range(4):

            response = self.reset_student_password(
                admin_password='WrongAdminPassword!'
            )

            self.assertEqual(response.status_code, 400)

        response = self.reset_student_password(
            admin_password='WrongAdminPassword!'
        )

        self.assertEqual(response.status_code, 429)

        response = self.reset_student_password()

        self.assertEqual(response.status_code, 429)


    # Test 19: Current session invalidated after change

    def test_password_change_invalidates_session(self):

        self.login_as(self.admin)

        self.change_password()

        response = self.client.get(
            reverse('api_current_user')
        )

        self.assertIn(response.status_code, [401, 403])


    # Test 20: Password verification limits are separate

    def test_separate_verification_limits(self):

        self.login_as(self.admin)

        for _ in range(5):

            self.reset_student_password(
                admin_password='WrongAdminPassword!'
            )

        response = self.change_password()

        self.assertEqual(response.status_code, 200)