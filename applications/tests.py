from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from jobs.models import Job
from .models import Application


class JobApplicationFlowTests(TestCase):
    def setUp(self):
        self.jobseeker = CustomUser.objects.create_user(
            username='application_jobseeker',
            password='TestPassword123!',
            role='jobseeker',
        )
        self.recruiter = CustomUser.objects.create_user(
            username='application_recruiter',
            password='TestPassword123!',
            role='recruiter',
        )
        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title='Junior Python Developer',
            company_name='Test Company',
            category='IT',
            location='Bhopal',
            employment_type='Full Time',
            salary_min=15000,
            salary_max=30000,
            description='Work on Python projects.',
            requirements='Python basics',
            required_skills='Python',
            is_active=True,
        )
        self.client.login(
            username='application_jobseeker',
            password='TestPassword123!',
        )

    def test_jobseeker_can_apply_once(self):
        url = reverse('applications:apply_job', args=[self.job.id])
        first_response = self.client.post(
            url,
            {'cover_letter': 'I am interested in this role.'},
        )

        self.assertEqual(first_response.status_code, 302)
        self.assertEqual(
            Application.objects.filter(
                applicant=self.jobseeker,
                job=self.job,
            ).count(),
            1,
        )

        second_response = self.client.post(
            url,
            {'cover_letter': 'Submitting a duplicate application.'},
        )

        self.assertEqual(second_response.status_code, 302)
        self.assertEqual(
            Application.objects.filter(
                applicant=self.jobseeker,
                job=self.job,
            ).count(),
            1,
        )
