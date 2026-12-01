
from django.urls import path
from . import views

app_name = 'jobseekers'

urlpatterns = [
    path('profile/edit/', views.profile_view, name='edit_profile'),
    path('profile/', views.view_profile, name='view_profile'),
    path('dashboard/',views.jobseeker_dashboard,name='jobseeker_dashboard'),
]
