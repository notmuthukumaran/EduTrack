from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


User = get_user_model()


class ReportSecurityTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin_user = User.objects.create_user(
            username='report_test_admin',
            password='TestPassword123!',
            role='admin'
        )

        cls.trainer_user = User.objects.create_user(
            username='report_test_trainer',
            password='TestPassword123!',
            role='trainer'
        )

        cls.student_user = User.objects.create_user(
            username='report_test_student',
            password='TestPassword123!',
            role='student'
        )

    report_urls = [
        'reports_dashboard',
        'student_performance_report',
        'attendance_leave_report',
        'financial_report',
        'course_performance_report',
        'trainer_performance_report',
        'consolidated_student_list',
    ]

    report_types = [
        'student-performance',
        'attendance-leave',
        'financial',
        'course-performance',
        'trainer-performance',
    ]

    def login_as(self, user):

        self.client.force_login(user)

        if user.role == 'student':

            user.active_session_key = (
                self.client.session.session_key
            )

            user.save(
                update_fields=['active_session_key']
            )

    def test_admin_can_access_reports(self):

        self.login_as(self.admin_user)

        for url_name in self.report_urls:

            with self.subTest(url=url_name):

                response = self.client.get(
                    reverse(url_name)
                )

                self.assertEqual(
                    response.status_code, 200
                )

    def test_student_cannot_access_reports(self):

        self.login_as(self.student_user)

        for url_name in self.report_urls:

            with self.subTest(url=url_name):

                response = self.client.get(
                    reverse(url_name)
                )

                self.assertEqual(
                    response.status_code, 403
                )

    def test_trainer_cannot_access_reports(self):

        self.login_as(self.trainer_user)

        for url_name in self.report_urls:

            with self.subTest(url=url_name):

                response = self.client.get(
                    reverse(url_name)
                )

                self.assertEqual(
                    response.status_code, 403
                )

    def test_unauthenticated_users_are_redirected(self):

        for url_name in self.report_urls:

            with self.subTest(url=url_name):

                response = self.client.get(
                    reverse(url_name)
                )

                self.assertEqual(
                    response.status_code, 302
                )

    def test_admin_can_download_reports(self):

        self.login_as(self.admin_user)

        for report_type in self.report_types:

            for file_format in ['csv', 'pdf']:

                with self.subTest(
                    report=report_type,
                    format=file_format
                ):

                    response = self.client.get(
                        reverse(
                            'export_report',
                            args=[
                                report_type,
                                file_format
                            ]
                        )
                    )

                    self.assertEqual(
                        response.status_code, 200
                    )

                    self.assertIn(
                        'attachment',
                        response['Content-Disposition']
                    )

                    if file_format == 'pdf':

                        self.assertEqual(
                            response['Content-Type'],
                            'application/pdf'
                        )

                        self.assertTrue(
                            response.content.startswith(
                                b'%PDF'
                            )
                        )

                    else:

                        self.assertIn(
                            'text/csv',
                            response['Content-Type']
                        )

    def test_unauthorized_exports_are_blocked(self):

        for user in [
            self.student_user,
            self.trainer_user
        ]:

            self.login_as(user)

            for report_type in self.report_types:

                for file_format in ['csv', 'pdf']:

                    with self.subTest(
                        role=user.role,
                        report=report_type,
                        format=file_format
                    ):

                        response = self.client.get(
                            reverse(
                                'export_report',
                                args=[
                                    report_type,
                                    file_format
                                ]
                            )
                        )

                        self.assertEqual(
                            response.status_code, 403
                        )

            self.client.logout()

    def test_invalid_export_format(self):

        self.login_as(self.admin_user)

        response = self.client.get(
            reverse(
                'export_report',
                args=[
                    'student-performance',
                    'invalid'
                ]
            )
        )

        self.assertEqual(response.status_code, 400)

    def test_invalid_report_type(self):

        self.login_as(self.admin_user)

        response = self.client.get(
            reverse(
                'export_report',
                args=['invalid', 'csv']
            )
        )

        self.assertEqual(response.status_code, 400)

    def test_missing_student_report(self):

        self.login_as(self.admin_user)

        response = self.client.get(
            reverse(
                'consolidated_student_report',
                args=[999999]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_missing_student_export(self):

        self.login_as(self.admin_user)

        for file_format in ['csv', 'pdf']:

            response = self.client.get(
                reverse(
                    'export_consolidated_student',
                    args=[999999, file_format]
                )
            )

            self.assertEqual(
                response.status_code, 404
            )

    def test_individual_student_reports_are_protected(self):

        for user in [
            self.student_user,
            self.trainer_user
        ]:

            self.login_as(user)

            response = self.client.get(
                reverse(
                    'consolidated_student_report',
                    args=[999999]
                )
            )

            self.assertEqual(
                response.status_code, 403
            )

            for file_format in ['csv', 'pdf']:

                response = self.client.get(
                    reverse(
                        'export_consolidated_student',
                        args=[999999, file_format]
                    )
                )

                self.assertEqual(
                    response.status_code, 403
                )

            self.client.logout()

    def test_post_requests_are_blocked(self):

        self.login_as(self.admin_user)

        for url_name in self.report_urls:

            response = self.client.post(
                reverse(url_name)
            )

            self.assertEqual(
                response.status_code, 405
            )