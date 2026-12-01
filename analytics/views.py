from datetime import date

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.http import HttpResponseForbidden
from django.db.models import Count
from django.db.models.functions import TruncMonth

from jobs.models import Job
from applications.models import Application
from companies.models import Company


User = get_user_model()


def get_last_six_months():
    today = date.today()
    months = []

    for i in range(5, -1, -1):
        month_number = today.month - i
        year = today.year

        while month_number <= 0:
            month_number += 12
            year -= 1

        months.append(date(year, month_number, 1))

    return months


@login_required
def admin_dashboard(request):

    # Only superusers or users with the admin role can access
    if not (
        request.user.is_superuser
        or getattr(request.user, 'role', '') == 'admin'
    ):
        return HttpResponseForbidden(
            "Access Denied: Administrator access only."
        )

    # Main statistics
    total_users = User.objects.count()
    total_jobs = Job.objects.count()
    active_jobs = Job.objects.filter(is_active=True).count()
    total_applications = Application.objects.count()

    total_jobseekers = User.objects.filter(role='jobseeker').count()
    total_recruiters = User.objects.filter(role='recruiter').count()

    # Count registered company profiles, including companies that have not
    # posted a job yet.
    total_companies = Company.objects.count()
    companies_posting_jobs = (
        Job.objects.values('company_name').distinct().count()
    )

    # Last six months
    months = get_last_six_months()
    first_month = months[0]

    jobs_by_month = (
        Job.objects.filter(created_at__date__gte=first_month)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    applications_by_month = (
        Application.objects.filter(applied_at__date__gte=first_month)
        .annotate(month=TruncMonth('applied_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    # Convert monthly results into chart-friendly dictionaries
    job_data = {
        item['month'].strftime('%Y-%m'): item['total']
        for item in jobs_by_month
    }

    application_data = {
        item['month'].strftime('%Y-%m'): item['total']
        for item in applications_by_month
    }

    month_labels = [month.strftime('%b %Y') for month in months]

    monthly_jobs = [
        job_data.get(month.strftime('%Y-%m'), 0)
        for month in months
    ]

    monthly_applications = [
        application_data.get(month.strftime('%Y-%m'), 0)
        for month in months
    ]

    # Application status distribution
    status_results = (
        Application.objects.values('status')
        .annotate(total=Count('id'))
        .order_by('status')
    )

    status_labels = [item['status'] for item in status_results]
    status_counts = [item['total'] for item in status_results]

    # Recent records
    recent_jobs = Job.objects.order_by('-created_at')[:5]
    recent_applications = Application.objects.select_related(
        'applicant', 'job'
    ).order_by('-applied_at')[:5]

    context = {
        'total_users': total_users,
        'total_companies': total_companies,
        'companies_posting_jobs': companies_posting_jobs,
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'total_applications': total_applications,
        'total_jobseekers': total_jobseekers,
        'total_recruiters': total_recruiters,

        'month_labels': month_labels,
        'monthly_jobs': monthly_jobs,
        'monthly_applications': monthly_applications,

        'status_labels': status_labels,
        'status_counts': status_counts,

        'recent_jobs': recent_jobs,
        'recent_applications': recent_applications,
    }

    return render(
        request,
        'analytics/admin_dashboard.html',
        context
    )