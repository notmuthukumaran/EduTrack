from django.contrib.auth import get_user_model
from django.test import TestCase

from rest_framework.test import APIClient


User = get_user_model()


class ManagementSecurityTests(TestCase):

    def setUp(self):

        self.client = APIClient()

        self.admin = User.objects.create_user(
            username='test_admin',
            password='AdminTest@12345',
            role='admin',
        )

        self.student = User.objects.create_user(
            username='test_student',
            password='StudentTest@12345',
            role='student',
        )

        self.trainer = User.objects.create_user(
            username='test_trainer',
            password='TrainerTest@12345',
            role='trainer',
        )

    def test_anonymous_cannot_access_students(self):

        response = self.client.get('/api/students/')

        self.assertIn(response.status_code, [401, 403])

    def test_anonymous_cannot_access_trainers(self):

        response = self.client.get('/api/trainers/')

        self.assertIn(response.status_code, [401, 403])

    def test_admin_can_access_students(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.get('/api/students/')

        self.assertEqual(response.status_code, 200)

    def test_admin_can_access_trainers(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.get('/api/trainers/')

        self.assertEqual(response.status_code, 200)

    def test_student_cannot_access_student_management(self):

        self.client.force_authenticate(user=self.student)

        response = self.client.get('/api/students/')

        self.assertEqual(response.status_code, 403)

    def test_student_cannot_access_trainer_management(self):

        self.client.force_authenticate(user=self.student)

        response = self.client.get('/api/trainers/')

        self.assertEqual(response.status_code, 403)

    def test_trainer_cannot_access_student_management(self):

        self.client.force_authenticate(user=self.trainer)

        response = self.client.get('/api/students/')

        self.assertEqual(response.status_code, 403)

    def test_trainer_cannot_access_trainer_management(self):

        self.client.force_authenticate(user=self.trainer)

        response = self.client.get('/api/trainers/')

        self.assertEqual(response.status_code, 403)

    def test_student_cannot_create_student(self):

        self.client.force_authenticate(user=self.student)

        response = self.client.post(
            '/api/students/',
            {},
            format='json',
        )

        self.assertEqual(response.status_code, 403)

    def test_trainer_cannot_create_trainer(self):

        self.client.force_authenticate(user=self.trainer)

        response = self.client.post(
            '/api/trainers/',
            {},
            format='json',
        )

        self.assertEqual(response.status_code, 403)

    def test_student_cannot_access_trainer_profile(self):

        self.client.force_authenticate(user=self.student)

        response = self.client.get('/api/trainers/profile/')

        self.assertEqual(response.status_code, 403)

    def test_trainer_cannot_access_student_profile(self):

        self.client.force_authenticate(user=self.trainer)

        response = self.client.get('/api/students/profile/')

        self.assertEqual(response.status_code, 403)

    def test_inactive_admin_cannot_access_management(self):

        self.admin.is_active = False
        self.admin.save(update_fields=['is_active'])

        self.client.force_authenticate(user=self.admin)

        response = self.client.get('/api/students/')

        self.assertEqual(response.status_code, 403)