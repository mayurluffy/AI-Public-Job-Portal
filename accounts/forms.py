
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser


class RegisterForm(UserCreationForm):

    email = forms.EmailField()
    phone = forms.CharField(max_length=15)
    
    role = forms.ChoiceField(
        choices=[
            ('jobseeker', 'Job Seeker'),
            ('recruiter', 'Recruiter'),
        ]
    )

    class Meta:
        model = CustomUser
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'role',
            'password1',
            'password2',
        ]
