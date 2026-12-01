from django.contrib import admin
from .models import Job, SavedJob


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'company_name',
        'category',
        'location',
        'employment_type',
        'is_active',
        'created_at'
    )

    list_filter = (
        'category',
        'employment_type',
        'is_active'
    )

    search_fields = (
        'title',
        'company_name',
        'location'
    )

    list_editable = ('is_active',)


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):

    list_display = ('user', 'job', 'saved_at')
    search_fields = ('user__username', 'job__title')