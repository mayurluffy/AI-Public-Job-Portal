
from django import forms
from .models import JobSeekerProfile


class JobSeekerProfileForm(forms.ModelForm):

    class Meta:
        model = JobSeekerProfile

        fields = [
            'profile_picture',
            'date_of_birth',
            'gender',
            'address',
            'city',
            'state',
            'qualification',
            'college',
            'graduation_year',
            'skills',
            'experience_type',
            'experience_years',
            'resume',
            'bio',
        ]

        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'bio': forms.Textarea(attrs={'rows': 4}),
            'skills': forms.Textarea(attrs={'rows': 3}),
        }
