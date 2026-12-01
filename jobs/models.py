from django.db import models
from django.conf import settings


class Job(models.Model):
    required_skills = models.TextField(blank=True, default='')

    CATEGORY_CHOICES = [
        ('IT', 'Information Technology'),
        ('DATA', 'Data Science'),
        ('AI', 'Artificial Intelligence'),
        ('WEB', 'Web Development'),
        ('HR', 'Human Resources'),
        ('FINANCE', 'Finance'),
        ('MARKETING', 'Marketing'),
        ('OTHER', 'Other'),
    ]

    EMPLOYMENT_CHOICES = [
        ('Full Time', 'Full Time'),
        ('Part Time', 'Part Time'),
        ('Internship', 'Internship'),
        ('Remote', 'Remote'),
        ('Contract', 'Contract'),
    ]

    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_jobs'
    )

    title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    location = models.CharField(max_length=200)
    employment_type = models.CharField(max_length=50, choices=EMPLOYMENT_CHOICES)

    salary_min = models.PositiveIntegerField(default=0)
    salary_max = models.PositiveIntegerField(default=0)

    description = models.TextField()
    requirements = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


# Saved Job Model
class SavedJob(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='saved_jobs'
    )

    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='saved_by_users'
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'job')

    def __str__(self):
        return f"{self.user} - {self.job.title}"