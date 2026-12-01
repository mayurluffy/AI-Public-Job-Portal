from django.urls import path
from . import views

app_name = 'companies'

urlpatterns = [
    path('profile/', views.company_profile, name='company_profile'),
    path('view/', views.view_company, name='view_company'),
]