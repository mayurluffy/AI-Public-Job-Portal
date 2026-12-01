from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser


class AdminDashboardAccessTests(TestCase):
    def test_jobseeker_is_denied_admin_dashboard(self):
        user = CustomUser.objects.create_user(
            username='analytics_jobseeker',
            password='TestPassword123!',
            role='jobseeker',
        )
        self.client.login(
            username=user.username,
            password='TestPassword123!',
        )

        response = self.client.get(reverse('admin_dashboard'))

        self.assertEqual(response.status_code, 403)

    def test_admin_role_can_open_admin_dashboard(self):
        user = CustomUser.objects.create_user(
            username='analytics_admin',
            password='TestPassword123!',
            role='admin',
        )
        self.client.login(
            username=user.username,
            password='TestPassword123!',
        )

        response = self.client.get(reverse('admin_dashboard'))

        self.assertEqual(response.status_code, 200)

    def test_superuser_can_open_admin_management_pages(self):
        user = CustomUser.objects.create_superuser(
            username='management_admin',
            email='management-admin@example.com',
            password='TestPassword123!',
        )
        self.client.login(
            username=user.username,
            password='TestPassword123!',
        )

        management_paths = [
            '/admin/accounts/customuser/',
            '/admin/companies/company/',
            '/admin/jobs/job/',
            '/admin/applications/application/',
            '/admin/interviews/interview/',
        ]
        for path in management_paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
