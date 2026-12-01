from django.contrib import admin
from .models import JobSeekerProfile


@admin.register(JobSeekerProfile)
class JobSeekerProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'qualification',
        'college',
        'graduation_year',
        'experience_type'
    )

    search_fields = (
        'user__username',
        'qualification',
        'college',
        'skills'
    )

    list_filter = ('experience_type', 'graduation_year')