from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser
from .models import Job, SavedJob


class SavedJobActionTests(TestCase):
    def setUp(self):
        self.jobseeker = CustomUser.objects.create_user(
            username='save_test_user',
            password='TestPassword123!',
            role='jobseeker',
        )
        self.recruiter = CustomUser.objects.create_user(
            username='save_test_recruiter',
            password='TestPassword123!',
            role='recruiter',
        )
        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title='Python Developer',
            company_name='Test Company',
            category='IT',
            location='Bhopal',
            employment_type='Full Time',
            salary_min=20000,
            salary_max=40000,
            description='Build Python applications.',
            requirements='Python',
            required_skills='Python',
            is_active=True,
        )
        self.client.login(
            username='save_test_user',
            password='TestPassword123!',
        )

    def test_saving_job_requires_post(self):
        response = self.client.get(
            reverse('jobs:save_job', args=[self.job.id])
        )

        self.assertEqual(response.status_code, 405)
        self.assertEqual(SavedJob.objects.count(), 0)

    def test_job_can_be_saved_and_removed_with_post(self):
        save_response = self.client.post(
            reverse('jobs:save_job', args=[self.job.id])
        )

        self.assertEqual(save_response.status_code, 302)
        self.assertTrue(
            SavedJob.objects.filter(user=self.jobseeker, job=self.job).exists()
        )

        remove_response = self.client.post(
            reverse('jobs:remove_saved_job', args=[self.job.id])
        )

        self.assertEqual(remove_response.status_code, 302)
        self.assertFalse(
            SavedJob.objects.filter(user=self.jobseeker, job=self.job).exists()
        )


class PortalPageSmokeTests(TestCase):
    def setUp(self):
        from applications.models import Application
        from companies.models import Company
        from interviews.models import Interview
        from notifications.models import Notification
        from jobseekers.models import JobSeekerProfile

        self.jobseeker = CustomUser.objects.create_user(
            username='smoke_jobseeker',
            password='TestPassword123!',
            role='jobseeker',
        )
        self.recruiter = CustomUser.objects.create_user(
            username='smoke_recruiter',
            password='TestPassword123!',
            role='recruiter',
        )
        JobSeekerProfile.objects.create(
            user=self.jobseeker,
            skills='python, django',
        )
        Company.objects.create(
            owner=self.recruiter,
            company_name='Smoke Test Company',
            industry='IT',
            website='https://example.com',
            description='A company for portal page tests.',
            address='Test address',
            city='Bhopal',
            state='Madhya Pradesh',
            is_verified=True,
        )
        self.job = Job.objects.create(
            recruiter=self.recruiter,
            title='Python Developer',
            company_name='Smoke Test Company',
            category='IT',
            location='Bhopal',
            employment_type='Full Time',
            description='Develop Python applications.',
            requirements='Python and Django',
            required_skills='Python, Django',
            is_active=True,
        )
        self.application = Application.objects.create(
            applicant=self.jobseeker,
            job=self.job,
            cover_letter='I would like to apply.',
        )
        Interview.objects.create(
            application=self.application,
            interview_date='2027-01-15',
            interview_time='10:00',
            interview_type='Online',
            location_or_link='https://example.com/interview',
            instructions='Join five minutes early.',
            created_by=self.recruiter,
        )
        Notification.objects.create(
            recipient=self.jobseeker,
            message='Smoke test notification.',
        )

    def assert_pages_render(self, url_names):
        for url_name, args in url_names:
            with self.subTest(url=url_name):
                response = self.client.get(reverse(url_name, args=args))
                self.assertEqual(response.status_code, 200)

    def test_jobseeker_pages_render(self):
        self.client.login(
            username='smoke_jobseeker',
            password='TestPassword123!',
        )
        self.assert_pages_render([
            ('jobseekers:jobseeker_dashboard', None),
            ('jobseekers:view_profile', None),
            ('jobseekers:edit_profile', None),
            ('jobs:job_list', None),
            ('jobs:job_detail', [self.job.id]),
            ('jobs:saved_jobs', None),
            ('applications:my_applications', None),
            ('notifications:notification_list', None),
            ('interviews:interview_list', None),
            ('ai_engine:analyze_resume', None),
            ('ai_engine:job_recommendations', None),
        ])

    def test_recruiter_pages_render(self):
        self.client.login(
            username='smoke_recruiter',
            password='TestPassword123!',
        )
        self.assert_pages_render([
            ('jobs:recruiter_dashboard', None),
            ('jobs:my_jobs', None),
            ('jobs:edit_job', [self.job.id]),
            ('jobs:delete_job', [self.job.id]),
            ('companies:company_profile', None),
            ('companies:view_company', None),
            ('applications:recruiter_applications', None),
            ('applications:candidate_details', [self.application.id]),
            ('interviews:interview_list', None),
            ('interviews:schedule_interview', [self.application.id]),
            ('notifications:notification_list', None),
        ])
