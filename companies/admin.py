from django.contrib import admin
from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):

    list_display = (
        'company_name',
        'industry',
        'city',
        'is_verified',
    )

    list_filter = ('is_verified', 'industry', 'state')

    search_fields = ('company_name', 'city')

    list_editable = ('is_verified',)
