from django.contrib import admin
from .models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):

    list_display = (
        'application',
        'interview_date',
        'interview_time',
        'interview_type',
        'created_by',
    )

    list_filter = ('interview_type', 'interview_date')

    search_fields = ('application__applicant__username',)