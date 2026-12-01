from accounts.decorators import role_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q
from applications.models import Application
from .models import Job,SavedJob
from .forms import JobForm
from interviews.models import Interview
from companies.models import Company


def job_list(request):
    jobs = Job.objects.filter(is_active=True)

    # Search by title or company
    search = request.GET.get('q', '')
    if search:
        jobs = jobs.filter(
            title__icontains=search
        ) | jobs.filter(
            company_name__icontains=search
        )

    # Filter by location
    location = request.GET.get('location', '')
    if location:
        jobs = jobs.filter(location__icontains=location)

    # Filter by category
    category = request.GET.get('category', '')
    if category:
        jobs = jobs.filter(category=category)

    # Filter by employment type
    employment_type = request.GET.get('employment_type', '')
    if employment_type:
        jobs = jobs.filter(employment_type=employment_type)

    # Filter by minimum salary
    salary = request.GET.get('salary', '')
    if salary:
        try:
            jobs = jobs.filter(salary_max__gte=int(salary))
        except ValueError:
            pass

    # Sorting
    sort = request.GET.get('sort', 'newest')

    if sort == 'salary_high':
        jobs = jobs.order_by('-salary_max')
    elif sort == 'salary_low':
        jobs = jobs.order_by('salary_min')
    else:
        jobs = jobs.order_by('-created_at')

        # Pagination – 10 jobs per page
    paginator = Paginator(jobs, 10)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'jobs/job_list.html', {
        'jobs': page_obj,
        'page_obj': page_obj,
        'search': search,
        'location': location,
        'category': category,
        'employment_type': employment_type,
        'salary': salary,
        'sort': sort,
        'category_choices': Job.CATEGORY_CHOICES,
        'employment_choices': Job.EMPLOYMENT_CHOICES,
    })
@role_required('recruiter')
def create_job(request):

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if not company:
        messages.warning(
            request,
            "Please create your company profile first."
        )
        return redirect('companies:company_profile')

    if not company.is_verified:
        messages.warning(
            request,
            "Your company must be verified before posting jobs."
        )
        return redirect('companies:view_company')

    if request.method == 'POST':
        form = JobForm(request.POST)

        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()

            messages.success(request, "Job posted successfully!")
            return redirect('jobs:job_list')

    else:
        form = JobForm()

    return render(
        request,
        'jobs/create_job.html',
        {'form': form}
    )
@role_required('recruiter')
def edit_job(request, job_id):

    job = get_object_or_404(
        Job,
        id=job_id,
        recruiter=request.user
    )

    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)

        if form.is_valid():
            form.save()
            messages.success(request, "Job updated successfully!")
            return redirect('jobs:my_jobs')

    else:
        form = JobForm(instance=job)

    return render(request, 'jobs/edit_job.html', {
        'form': form,
        'job': job
    })
@role_required('recruiter')
def delete_job(request, job_id):
    job = get_object_or_404(
        Job,
        id=job_id,
        recruiter=request.user
    )

    if request.method == 'POST':
        job.delete()
        messages.success(request, "Job deleted successfully!")
        return redirect('jobs:my_jobs')

    return render(request, 'jobs/delete_job.html', {'job': job})
@role_required('recruiter')
def toggle_job_status(request, job_id):
    job = get_object_or_404(
        Job,
        id=job_id,
        recruiter=request.user
    )

    if request.method == 'POST':
        job.is_active = not job.is_active
        job.save()

        messages.success(
            request,
            "Job status updated successfully!"
        )

    return redirect('jobs:my_jobs')
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)

    if not job.is_active:
        if not request.user.is_authenticated:
            return redirect('accounts:login')

        if request.user != job.recruiter:
            return redirect('jobs:job_list')

    company = Company.objects.filter(
        owner=job.recruiter
    ).first()

    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'company': company,
    })
@role_required('recruiter')
def recruiter_dashboard(request):

    if request.user.role != 'recruiter':
        return redirect('accounts:dashboard')

    # Jobs posted by this recruiter
    my_jobs = Job.objects.filter(
        recruiter=request.user
    ).order_by('-created_at')

    total_jobs = my_jobs.count()

    active_jobs = my_jobs.filter(
        is_active=True
    ).count()

    # Applications received for recruiter's jobs
    applications = Application.objects.filter(
        job__recruiter=request.user
    ).select_related(
        'applicant', 'job'
    ).order_by('-applied_at')

    total_applications = applications.count()

    pending_applications = applications.filter(
        status='Pending'
    ).count()

    shortlisted_applications = applications.filter(
        status='Shortlisted'
    ).count()

    total_interviews = Interview.objects.filter(
        created_by=request.user
    ).count()

    recent_jobs = my_jobs[:5]
    recent_applications = applications[:5]

    context = {
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'shortlisted_applications': shortlisted_applications,
        'recent_jobs': recent_jobs,
        'recent_applications': recent_applications,
        'total_interviews': total_interviews,
    }

    return render(
        request,
        'jobs/recruiter_dashboard.html',
        context
    )
@role_required('recruiter')
def my_jobs(request):

    jobs = Job.objects.filter(
        recruiter=request.user
    ).order_by('-created_at')

    return render(request, 'jobs/my_jobs.html', {
        'jobs': jobs
    })
@role_required('jobseeker')
@require_POST
def save_job(request, job_id):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    job = get_object_or_404(Job, id=job_id, is_active=True)

    SavedJob.objects.get_or_create(
        user=request.user,
        job=job
    )

    messages.success(request, "Job saved successfully!")

    return redirect('jobs:job_list')


@role_required('jobseeker')
def saved_jobs(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    saved = SavedJob.objects.filter(
        user=request.user
    ).select_related('job').order_by('-saved_at')

    return render(
        request,
        'jobs/saved_jobs.html',
        {'saved_jobs': saved}
    )
@role_required('jobseeker')
@require_POST
def remove_saved_job(request, job_id):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    SavedJob.objects.filter(
        user=request.user,
        job_id=job_id
    ).delete()

    messages.success(request, "Saved job removed.")

    return redirect('jobs:saved_jobs')