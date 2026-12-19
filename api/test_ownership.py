
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from students.models import Student
from trainers.models import Trainer

from courses.models import (
    Course,
    CourseTrainer,
    Enrollment,
)

from fees.models import FeeAccount
from leaves.models import LeaveApplication

from api.student_views import student_profile_api

from api.student_fee_views import (
    student_fee_list_api,
    student_fee_detail_api,
)

from api.student_leave_views import (
    student_leave_detail_api,
    student_cancel_leave_api,
)

from api.portal_course_views import (
    student_course_detail_api,
    trainer_course_detail_api,
)


User = get_user_model()


class RecordOwnershipTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.password = 'EduTrack-Test@2026!'

        today = timezone.localdate()


        # ==========================================
        # Create Student Accounts
        # ==========================================

        cls.user_a = User.objects.create_user(
            username='ownership_student_a',
            password=cls.password,
            role='student'
        )

        cls.user_b = User.objects.create_user(
            username='ownership_student_b',
            password=cls.password,
            role='student'
        )

        cls.student_a = Student.objects.create(
            user=cls.user_a,
            student_id='TEST-ST001',
            phone='9000000001',
            date_of_birth=date(2003, 1, 1),
            gender='male',
            address='Test Address A',
            qualification='Graduate',
            joining_date=today,
            status='active'
        )

        cls.student_b = Student.objects.create(
            user=cls.user_b,
            student_id='TEST-ST002',
            phone='9000000002',
            date_of_birth=date(2003, 2, 1),
            gender='male',
            address='Test Address B',
            qualification='Graduate',
            joining_date=today,
            status='active'
        )


        # ==========================================
        # Create Trainer
        # ==========================================

        cls.trainer_user = User.objects.create_user(
            username='ownership_trainer',
            password=cls.password,
            role='trainer'
        )

        cls.trainer = Trainer.objects.create(
            user=cls.trainer_user,
            trainer_id='TEST-TR001',
            phone='9000000003',
            date_of_birth=date(1995, 1, 1),
            gender='male',
            address='Test Trainer Address',
            qualification='Graduate',
            specialization='Python',
            experience=3,
            joining_date=today,
            status='active'
        )


        # ==========================================
        # Create Courses
        # ==========================================

        cls.course_a = Course.objects.create(
            course_code='TEST-C001',
            course_name='Python Full Stack',
            duration_months=6,
            course_fee=Decimal('25000.00'),
            status='active'
        )

        cls.course_b = Course.objects.create(
            course_code='TEST-C002',
            course_name='Data Analytics',
            duration_months=4,
            course_fee=Decimal('20000.00'),
            status='active'
        )


        # ==========================================
        # Create Enrollments
        # ==========================================

        cls.enrollment_a = Enrollment.objects.create(
            student=cls.student_a,
            course=cls.course_a,
            enrollment_date=today,
            agreed_fee=Decimal('25000.00'),
            status='active'
        )

        cls.enrollment_b = Enrollment.objects.create(
            student=cls.student_b,
            course=cls.course_b,
            enrollment_date=today,
            agreed_fee=Decimal('20000.00'),
            status='active'
        )


        # ==========================================
        # Assign Trainer to Course A Only
        # ==========================================

        CourseTrainer.objects.create(
            trainer=cls.trainer,
            course=cls.course_a,
            is_active=True
        )


        # ==========================================
        # Create Fee Accounts
        # ==========================================

        cls.fee_a = FeeAccount.objects.create(
            enrollment=cls.enrollment_a,
            original_fee=Decimal('25000.00')
        )

        cls.fee_b = FeeAccount.objects.create(
            enrollment=cls.enrollment_b,
            original_fee=Decimal('20000.00')
        )


        # ==========================================
        # Create Leave Applications
        # ==========================================

        cls.leave_a = LeaveApplication.objects.create(
            student=cls.student_a,
            leave_type='personal',
            start_date=today + timedelta(days=1),
            end_date=today + timedelta(days=2),
            reason='Test Student A Leave',
            status='pending'
        )

        cls.leave_b = LeaveApplication.objects.create(
            student=cls.student_b,
            leave_type='personal',
            start_date=today + timedelta(days=1),
            end_date=today + timedelta(days=2),
            reason='Test Student B Leave',
            status='pending'
        )


    # ==============================================
    # Authentication Helper
    # ==============================================

    def login_as(self, user):

        response = self.client.post(
            reverse('api_login'),
            data={
                'username': user.username,
                'password': self.password,
            },
            content_type='application/json'
        )

        self.assertEqual(
            response.status_code,
            200
        )


    # ==============================================
    # Student Profile Protection
    # ==============================================

    def test_student_can_access_own_profile(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(student_profile_api)
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()['student_id'],
            self.student_a.student_id
        )


    # ==============================================
    # Fee Ownership Protection
    # ==============================================

    def test_student_can_access_own_fee_account(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(
                student_fee_detail_api,
                kwargs={'id': self.fee_a.id}
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_student_cannot_access_other_fee_account(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(
                student_fee_detail_api,
                kwargs={'id': self.fee_b.id}
            )
        )

        self.assertEqual(
            response.status_code,
            404
        )


    def test_fee_list_contains_only_own_accounts(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(student_fee_list_api)
        )

        self.assertEqual(
            response.status_code,
            200
        )

        data = response.json()

        self.assertEqual(
            data['summary']['total_fee_accounts'],
            1
        )

        account_ids = [
            account['id']
            for account in data['fee_accounts']
        ]

        self.assertIn(
            self.fee_a.id,
            account_ids
        )

        self.assertNotIn(
            self.fee_b.id,
            account_ids
        )


    # ==============================================
    # Leave Ownership Protection
    # ==============================================

    def test_student_can_access_own_leave(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(
                student_leave_detail_api,
                kwargs={'id': self.leave_a.id}
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_student_cannot_access_other_leave(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(
                student_leave_detail_api,
                kwargs={'id': self.leave_b.id}
            )
        )

        self.assertEqual(
            response.status_code,
            404
        )


    def test_student_cannot_cancel_other_leave(self):

        self.login_as(self.user_a)

        response = self.client.post(
            reverse(
                student_cancel_leave_api,
                kwargs={'id': self.leave_b.id}
            ),
            data={
                'cancellation_reason':
                    'Unauthorized cancellation test'
            },
            content_type='application/json'
        )

        self.assertEqual(
            response.status_code,
            404
        )

        self.leave_b.refresh_from_db()

        self.assertEqual(
            self.leave_b.status,
            'pending'
        )

        self.assertIsNone(
            self.leave_b.cancelled_by
        )


    # ==============================================
    # Student Course Access Protection
    # ==============================================

    def test_student_can_access_enrolled_course(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(
                student_course_detail_api,
                kwargs={'course_id': self.course_a.id}
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_student_cannot_access_unenrolled_course(self):

        self.login_as(self.user_a)

        response = self.client.get(
            reverse(
                student_course_detail_api,
                kwargs={'course_id': self.course_b.id}
            )
        )

        self.assertEqual(
            response.status_code,
            404
        )


    # ==============================================
    # Trainer Course Access Protection
    # ==============================================

    def test_trainer_can_access_assigned_course(self):

        self.login_as(self.trainer_user)

        response = self.client.get(
            reverse(
                trainer_course_detail_api,
                kwargs={'course_id': self.course_a.id}
            )
        )

        self.assertEqual(
            response.status_code,
            200
        )


    def test_trainer_cannot_access_unassigned_course(self):

        self.login_as(self.trainer_user)

        response = self.client.get(
            reverse(
                trainer_course_detail_api,
                kwargs={'course_id': self.course_b.id}
            )
        )

        self.assertEqual(
            response.status_code,
            404
        )


    def test_trainer_cannot_access_student_fee_portal(self):

        self.login_as(self.trainer_user)

        response = self.client.get(
            reverse(student_fee_list_api)
        )

        self.assertEqual(
            response.status_code,
            403
        )
