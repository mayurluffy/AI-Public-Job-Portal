
from django.db import models
from django.conf import settings


class JobSeekerProfile(models.Model):

    EXPERIENCE_CHOICES = [
        ('fresher', 'Fresher'),
        ('experienced', 'Experienced'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True
    )

    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)

    qualification = models.CharField(max_length=150, blank=True)
    college = models.CharField(max_length=200, blank=True)
    graduation_year = models.IntegerField(null=True, blank=True)

    skills = models.TextField(
        blank=True,
        help_text="Enter skills separated by commas"
    )

    experience_type = models.CharField(
        max_length=20,
        choices=EXPERIENCE_CHOICES,
        default='fresher'
    )

    experience_years = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0
    )

    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True
    )

    bio = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username
