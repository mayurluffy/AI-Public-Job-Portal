
from django import forms
from .models import Company


class CompanyForm(forms.ModelForm):

    class Meta:
        model = Company

        fields = [
            'company_name',
            'industry',
            'website',
            'description',
            'address',
            'city',
            'state',
            'logo',
        ]

        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
