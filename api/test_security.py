
import json

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from axes.models import AccessAttempt


User = get_user_model()


class AuthenticationSecurityTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.password = 'EduTrack-Test@2026!'

        cls.admin = User.objects.create_user(
            username='security_admin',
            password=cls.password,
            role='admin'
        )

        cls.trainer = User.objects.create_user(
            username='security_trainer',
            password=cls.password,
            role='trainer'
        )

        cls.student = User.objects.create_user(
            username='security_student',
            password=cls.password,
            role='student'
        )

        cls.inactive_student = User.objects.create_user(
            username='security_inactive',
            password=cls.password,
            role='student',
            is_active=False
        )


    # ==============================================
    # Helper Functions
    # ==============================================

    def login_user(self, client, user, password=None):

        return client.post(

            reverse('api_login'),

            data=json.dumps({

                'username': user.username,

                'password': (
                    self.password
                    if password is None
                    else password
                ),

            }),

            content_type='application/json'

        )


    # ==============================================
    # Authentication Tests
    # ==============================================

    def test_anonymous_access_denied(self):

        response = self.client.get(
            reverse('api_current_user')
        )

        self.assertIn(
            response.status_code,
            [401, 403]
        )


    def test_valid_login(self):

        response = self.login_user(
            self.client,
            self.student
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_invalid_password(self):

        response = self.login_user(
            self.client,
            self.student,
            password='IncorrectPassword'
        )

        self.assertEqual(
            response.status_code,
            401
        )


    def test_inactive_account_cannot_login(self):

        response = self.login_user(
            self.client,
            self.inactive_student
        )

        self.assertIn(
            response.status_code,
            [401, 403]
        )


    # ==============================================
    # Role-Based Access Control
    # ==============================================

    def test_admin_access_allowed(self):

        self.login_user(
            self.client,
            self.admin
        )

        response = self.client.get(
            reverse('api_admin_access')
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_student_admin_access_denied(self):

        self.login_user(
            self.client,
            self.student
        )

        response = self.client.get(
            reverse('api_admin_access')
        )

        self.assertEqual(
            response.status_code,
            403
        )


    def test_trainer_admin_access_denied(self):

        self.login_user(
            self.client,
            self.trainer
        )

        response = self.client.get(
            reverse('api_admin_access')
        )

        self.assertEqual(
            response.status_code,
            403
        )


    def test_student_management_access_denied(self):

        self.login_user(
            self.client,
            self.student
        )

        response = self.client.get(
            reverse('api_student_list_create')
        )

        self.assertEqual(
            response.status_code,
            403
        )


    def test_student_trainer_access_denied(self):

        self.login_user(
            self.client,
            self.student
        )

        response = self.client.get(
            reverse('api_trainer_access')
        )

        self.assertEqual(
            response.status_code,
            403
        )


    def test_trainer_student_access_denied(self):

        self.login_user(
            self.client,
            self.trainer
        )

        response = self.client.get(
            reverse('api_student_access')
        )

        self.assertEqual(
            response.status_code,
            403
        )


    # ==============================================
    # Single-Session Protection
    # ==============================================

    def test_student_previous_session_invalidated(self):

        first_browser = Client()

        second_browser = Client()

        first_login = self.login_user(
            first_browser,
            self.student
        )

        self.assertEqual(
            first_login.status_code,
            200
        )

        second_login = self.login_user(
            second_browser,
            self.student
        )

        self.assertEqual(
            second_login.status_code,
            200
        )

        old_session = first_browser.get(
            reverse('api_current_user')
        )

        new_session = second_browser.get(
            reverse('api_current_user')
        )

        self.assertEqual(
            old_session.status_code,
            401
        )

        self.assertEqual(
            old_session.json().get('code'),
            'session_expired'
        )

        self.assertEqual(
            new_session.status_code,
            200
        )


    # ==============================================
    # Logout Protection
    # ==============================================

    def test_logout_invalidates_session(self):

        self.login_user(
            self.client,
            self.student
        )

        response = self.client.post(
            reverse('api_logout')
        )

        self.assertEqual(
            response.status_code,
            200
        )

        response = self.client.get(
            reverse('api_current_user')
        )

        self.assertIn(
            response.status_code,
            [401, 403]
        )

        self.student.refresh_from_db()

        self.assertIsNone(
            self.student.active_session_key
        )


    # ==============================================
    # CSRF Protection
    # ==============================================

    def test_login_without_csrf_denied(self):

        csrf_client = Client(
            enforce_csrf_checks=True
        )

        response = self.login_user(
            csrf_client,
            self.student
        )

        self.assertEqual(
            response.status_code,
            403
        )


    def test_login_with_valid_csrf_allowed(self):

        csrf_client = Client(
            enforce_csrf_checks=True
        )

        csrf_response = csrf_client.get(
            reverse('api_csrf')
        )

        csrf_token = csrf_response.json()['csrfToken']

        response = csrf_client.post(

            reverse('api_login'),

            data=json.dumps({

                'username': self.student.username,

                'password': self.password,

            }),

            content_type='application/json',

            HTTP_X_CSRFTOKEN=csrf_token

        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_logout_without_csrf_denied(self):

        csrf_client = Client(
            enforce_csrf_checks=True
        )

        csrf_response = csrf_client.get(
            reverse('api_csrf')
        )

        csrf_token = csrf_response.json()['csrfToken']

        login_response = csrf_client.post(

            reverse('api_login'),

            data=json.dumps({

                'username': self.student.username,

                'password': self.password,

            }),

            content_type='application/json',

            HTTP_X_CSRFTOKEN=csrf_token

        )

        self.assertEqual(
            login_response.status_code,
            200
        )

        response = csrf_client.post(
            reverse('api_logout')
        )

        self.assertEqual(
            response.status_code,
            403
        )


    # ==============================================
    # Login Rate Limiting
    # ==============================================

    def test_login_rate_limit(self):

        for attempt in range(5):

            response = self.login_user(

                self.client,

                self.student,

                password='IncorrectPassword'

            )

            if attempt < 4:

                self.assertEqual(
                    response.status_code,
                    401
                )

        self.assertEqual(
            response.status_code,
            429
        )

        response = self.login_user(
            self.client,
            self.student
        )

        self.assertEqual(
            response.status_code,
            429
        )

        self.assertTrue(

            AccessAttempt.objects.filter(
                username=self.student.username
            ).exists()

        )


    def test_lockout_does_not_block_other_users(self):

        for attempt in range(5):

            self.login_user(

                self.client,

                self.student,

                password='IncorrectPassword'

            )

        response = self.login_user(
            self.client,
            self.trainer
        )

        self.assertEqual(
            response.status_code,
            200
        )


    # ==============================================
    # Sensitive User Information
    # ==============================================

    def test_password_not_exposed(self):

        self.login_user(
            self.client,
            self.student
        )

        response = self.client.get(
            reverse('api_current_user')
        )

        self.assertEqual(
            response.status_code,
            200
        )

        user_data = response.json()['user']

        self.assertNotIn(
            'password',
            user_data
        )

        self.assertNotIn(
            'active_session_key',
            user_data
        )
