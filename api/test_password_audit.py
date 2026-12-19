from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import PasswordAuditLog


User = get_user_model()


class PasswordAuditHistoryTests(TestCase):

    PASSWORD = 'EduTrack-Test@2026!'


    @classmethod
    def setUpTestData(cls):

        cls.admin = User.objects.create_user(

            username='audit_admin',

            password=cls.PASSWORD,

            role='admin',

        )

        cls.student = User.objects.create_user(

            username='audit_student',

            password=cls.PASSWORD,

            role='student',

        )

        cls.trainer = User.objects.create_user(

            username='audit_trainer',

            password=cls.PASSWORD,

            role='trainer',

        )

        PasswordAuditLog.objects.create(

            user=cls.student,

            performed_by=cls.admin,

            action='reset',

        )

        PasswordAuditLog.objects.create(

            user=cls.trainer,

            performed_by=cls.trainer,

            action='changed',

        )


    def login_as(self, user):

        response = self.client.post(

            reverse('api_login'),

            {

                'username': user.username,

                'password': self.PASSWORD,

            },

            content_type='application/json'

        )

        self.assertEqual(response.status_code, 200)


    def get_history(self, params=None):

        return self.client.get(

            reverse('api_password_audit_history'),

            params or {}

        )


    # Test 1: Anonymous access blocked

    def test_anonymous_access_denied(self):

        response = self.get_history()

        self.assertIn(response.status_code, [401, 403])


    # Test 2: Admin access

    def test_admin_can_view_history(self):

        self.login_as(self.admin)

        response = self.get_history()

        self.assertEqual(response.status_code, 200)

        self.assertEqual(

            response.json()['summary']['total'],

            2

        )


    # Test 3: Student access blocked

    def test_student_access_denied(self):

        self.login_as(self.student)

        response = self.get_history()

        self.assertEqual(response.status_code, 403)


    # Test 4: Trainer access blocked

    def test_trainer_access_denied(self):

        self.login_as(self.trainer)

        response = self.get_history()

        self.assertEqual(response.status_code, 403)


    # Test 5: Role filter

    def test_role_filter(self):

        self.login_as(self.admin)

        response = self.get_history({

            'role': 'student'

        })

        records = response.json()['results']

        self.assertEqual(len(records), 1)

        self.assertEqual(records[0]['role'], 'student')


    # Test 6: Action filter

    def test_action_filter(self):

        self.login_as(self.admin)

        response = self.get_history({

            'action': 'reset'

        })

        records = response.json()['results']

        self.assertEqual(len(records), 1)

        self.assertEqual(records[0]['action'], 'reset')


    # Test 7: Search

    def test_search_filter(self):

        self.login_as(self.admin)

        response = self.get_history({

            'search': 'audit_trainer'

        })

        records = response.json()['results']

        self.assertEqual(len(records), 1)

        self.assertEqual(

            records[0]['username'],

            'audit_trainer'

        )


    # Test 8: Password information never exposed

    def test_sensitive_fields_not_exposed(self):

        self.login_as(self.admin)

        response = self.get_history()

        allowed_fields = {

            'id',

            'username',

            'full_name',

            'role',

            'action',

            'action_display',

            'performed_by',

            'performed_by_username',

            'created_at',

        }

        for record in response.json()['results']:

            self.assertEqual(

                set(record.keys()),

                allowed_fields

            )

        self.assertNotContains(response, self.PASSWORD)

        self.assertNotContains(response, self.student.password)


    # Test 9: Pagination

    def test_pagination(self):

        self.login_as(self.admin)

        for _ in range(10):

            PasswordAuditLog.objects.create(

                user=self.student,

                performed_by=self.admin,

                action='reset',

            )

        response = self.get_history({

            'page': 2

        })

        data = response.json()

        self.assertEqual(

            data['pagination']['total_records'],

            12

        )

        self.assertEqual(

            data['pagination']['current_page'],

            2

        )

        self.assertEqual(len(data['results']), 2)


    # Test 10: Audit history is read-only

    def test_audit_history_read_only(self):

        self.login_as(self.admin)

        response = self.client.post(

            reverse('api_password_audit_history'),

            {},

            content_type='application/json'

        )

        self.assertEqual(response.status_code, 405)