from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from accounts.models import CustomUser
from jobseekers.models import JobSeekerProfile
from jobs.models import Job
from .views import detect_skills, normalize_skill


class ResumeSkillDetectionTests(SimpleTestCase):
    def test_skill_aliases_are_normalized(self):
        detected = detect_skills('I know ML, JS, CPP and Python.')

        self.assertIn('machine learning', detected)
        self.assertIn('javascript', detected)
        self.assertIn('c++', detected)
        self.assertIn('python', detected)

    def test_c_and_cpp_are_detected_separately(self):
        detected = detect_skills('Experience with C and C++ programming.')

        self.assertIn('c', detected)
        self.assertIn('c++', detected)

    def test_required_skill_aliases_normalize_to_standard_names(self):
        self.assertEqual(normalize_skill(' ML '), 'machine learning')
        self.assertEqual(normalize_skill('JS'), 'javascript')
        self.assertEqual(normalize_skill('CPP'), 'c++')


class ResumeAnalyzerViewTests(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='resume_test_user',
            password='TestPassword123!',
            role='jobseeker',
        )
        JobSeekerProfile.objects.create(
            user=self.user,
            skills='python',
        )
        self.recruiter = CustomUser.objects.create_user(
            username='resume_test_recruiter',
            password='TestPassword123!',
            role='recruiter',
        )
        Job.objects.create(
            recruiter=self.recruiter,
            title='Python Developer',
            company_name='Resume Test Company',
            category='IT',
            location='Bhopal',
            employment_type='Full Time',
            description='Develop Python applications.',
            requirements='Python programming',
            required_skills='Python',
            is_active=True,
        )
        self.client.login(
            username='resume_test_user',
            password='TestPassword123!',
        )

    def test_match_label_is_passed_to_analyzer_template(self):
        response = self.client.get(reverse('ai_engine:analyze_resume'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['recommendations'][0]['match_label'],
            'Excellent Match',
        )
        self.assertContains(response, 'Excellent Match')


class JobRecommendationsAliasTests(TestCase):
    def test_alias_skills_match_job_requirements(self):
        user = CustomUser.objects.create_user(
            username='alias_recommendation_user',
            password='TestPassword123!',
            role='jobseeker',
        )
        JobSeekerProfile.objects.create(
            user=user,
            skills='machine learning, javascript, c++, python',
        )
        recruiter = CustomUser.objects.create_user(
            username='alias_recommendation_recruiter',
            password='TestPassword123!',
            role='recruiter',
        )
        Job.objects.create(
            recruiter=recruiter,
            title='AI Developer',
            company_name='Alias Test Company',
            category='AI',
            location='Bhopal',
            employment_type='Full Time',
            description='Work with ML, JS and CPP technologies.',
            requirements='ML, JS, CPP',
            required_skills='ML, JS, CPP',
            is_active=True,
        )
        self.client.login(
            username='alias_recommendation_user',
            password='TestPassword123!',
        )

        response = self.client.get(
            reverse('ai_engine:job_recommendations')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['recommended_jobs']), 1)
        recommendation = response.context['recommended_jobs'][0]
        self.assertEqual(
            set(recommendation['matched_skills']),
            {'machine learning', 'javascript', 'c++'},
        )
        self.assertEqual(recommendation['missing_skills'], [])
