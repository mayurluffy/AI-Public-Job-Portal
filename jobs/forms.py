
from django import forms
from .models import Job


class JobForm(forms.ModelForm):

    class Meta:
        model = Job
        fields = [
            'title',
            'company_name',
            'category',
            'location',
            'employment_type',
            'salary_min',
            'salary_max',
            'required_skills',
            'description',
            'requirements',
        ]

        widgets = {
            'required_skills': forms.Textarea(attrs={'rows': 3}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'requirements': forms.Textarea(attrs={'rows': 4}),
        }
