from django.urls import path
from . import views

app_name = 'ai_engine'

urlpatterns = [
    path('analyze-resume/', views.analyze_resume, name='analyze_resume'),
    path('job-recommendations/', views.job_recommendations, name='job_recommendations'),
]