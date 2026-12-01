from django.test import TestCase
from django.urls import reverse

from .models import CustomUser


class RoleDashboardTests(TestCase):
    def create_user(self, username, role):
        return CustomUser.objects.create_user(
            username=username,
            password='TestPassword123!',
            role=role,
        )

    def test_jobseeker_redirects_to_jobseeker_dashboard(self):
        user = self.create_user('test_jobseeker', 'jobseeker')
        self.client.login(username=user.username, password='TestPassword123!')

        response = self.client.get(reverse('accounts:dashboard'))

        self.assertRedirects(
            response,
            reverse('jobseekers:jobseeker_dashboard'),
            fetch_redirect_response=False,
        )

    def test_recruiter_redirects_to_recruiter_dashboard(self):
        user = self.create_user('test_recruiter', 'recruiter')
        self.client.login(username=user.username, password='TestPassword123!')

        response = self.client.get(reverse('accounts:dashboard'))

        self.assertRedirects(
            response,
            reverse('jobs:recruiter_dashboard'),
            fetch_redirect_response=False,
        )

    def test_admin_redirects_to_custom_admin_dashboard(self):
        user = self.create_user('test_admin', 'admin')
        self.client.login(username=user.username, password='TestPassword123!')

        response = self.client.get(reverse('accounts:dashboard'))

        self.assertRedirects(
            response,
            reverse('admin_dashboard'),
            fetch_redirect_response=False,
        )

    def test_admin_dashboard_is_accessible_to_admin_role(self):
        user = self.create_user('dashboard_admin', 'admin')
        self.client.login(username=user.username, password='TestPassword123!')

        response = self.client.get(reverse('admin_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'TOTAL USERS')
