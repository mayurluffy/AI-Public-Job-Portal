
from django.shortcuts import render

from jobs.models import Job
from companies.models import Company
from applications.models import Application


def home(request):

    total_jobs = Job.objects.filter(is_active=True).count()
    total_companies = Company.objects.count()
    total_applications = Application.objects.count()

    latest_jobs = Job.objects.filter(
        is_active=True
    ).order_by('-created_at')[:6]

    context = {
        'total_jobs': total_jobs,
        'total_companies': total_companies,
        'total_applications': total_applications,
        'latest_jobs': latest_jobs,
    }

    return render(request, 'home.html', context)
