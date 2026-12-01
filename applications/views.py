from accounts.decorators import role_required
from notifications.utils import create_notification
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from jobs.models import Job
from .models import Application
from notifications.models import Notification
from django.core.mail import send_mail

# JOB SEEKER: Apply for a job
@login_required
@role_required('jobseeker')
def apply_job(request, job_id):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    job = get_object_or_404(Job, id=job_id, is_active=True)

    if request.method == 'POST':

        if Application.objects.filter(
            applicant=request.user,
            job=job
        ).exists():

            messages.warning(request, "You already applied for this job.")
            return redirect('jobs:job_list')

        application = Application.objects.create(
            applicant=request.user,
            job=job,
            cover_letter=request.POST.get('cover_letter', '')
        )
        create_notification(
            recipient=job.recruiter,
            message=f"New application received from {request.user.username} for {job.title}."
        )

        create_notification(
            recipient=request.user,
            message=f"Your application for {job.title} was submitted successfully."
        )

        # Send application confirmation email
        if request.user.email:

            subject = 'Application Submitted Successfully - CareerConnect'

            message = f"""
Hello {request.user.username},

Your job application has been submitted successfully!

Job Title: {job.title}
Company: {job.company_name}
Application Date: {application.applied_at}

Thank you for using CareerConnect.

Best wishes,
CareerConnect Team
"""

            send_mail(
                subject,
                message,
                None,
                [request.user.email],
                fail_silently=True
            )

        messages.success(request, "Application submitted successfully!")

        return redirect('applications:my_applications')

    return render(request, 'applications/apply.html', {'job': job})

# JOB SEEKER: View own applications
@login_required
@role_required('jobseeker')
def my_applications(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    applications = Application.objects.filter(
        applicant=request.user
    ).select_related(
        'job'
    ).order_by('-applied_at')

    return render(
        request,
        'applications/my_applications.html',
        {'applications': applications}
    )


# RECRUITER: View applications for own jobs

@login_required
@role_required('recruiter')
def recruiter_applications(request):

    if request.user.role != 'recruiter':
        return redirect('accounts:dashboard')

    applications = Application.objects.filter(
        job__recruiter=request.user
    ).select_related(
        'applicant',
        'job'
    ).order_by('-applied_at')

    # Get filter values
    search = request.GET.get('search', '').strip()
    skills = request.GET.get('skills', '').strip()
    qualification = request.GET.get('qualification', '').strip()
    experience = request.GET.get('experience', '').strip()
    status = request.GET.get('status', '').strip()

    # Search by candidate name or email
    if search:
        applications = applications.filter(
            Q(applicant__username__icontains=search) |
            Q(applicant__first_name__icontains=search) |
            Q(applicant__last_name__icontains=search) |
            Q(applicant__email__icontains=search)
        )

    # Filter by candidate skills
    if skills:
        applications = applications.filter(
            applicant__jobseekerprofile__skills__icontains=skills
        )

    # Filter by qualification
    if qualification:
        applications = applications.filter(
            applicant__jobseekerprofile__qualification__icontains=qualification
        )

    # Filter by experience type
    if experience:
        applications = applications.filter(
            applicant__jobseekerprofile__experience_type=experience
        )

    # Filter by application status
    if status:
        applications = applications.filter(status=status)

    return render(
        request,
        'applications/recruiter_applications.html',
        {
            'applications': applications,
            'search': search,
            'skills': skills,
            'qualification': qualification,
            'experience': experience,
            'selected_status': status,
            'status_choices': Application.STATUS_CHOICES,
        }
    )

# RECRUITER: Update application status

# RECRUITER: Update application status
@login_required
@role_required('recruiter')
def update_application_status(request, application_id):

    application = get_object_or_404(
        Application,
        id=application_id,
        job__recruiter=request.user
    )

    if request.method == 'POST':

        new_status = request.POST.get('status')
        valid_statuses = dict(Application.STATUS_CHOICES)

        if new_status not in valid_statuses:
            messages.error(request, "Invalid application status.")
            return redirect('applications:recruiter_applications')

        old_status = application.status
        application.status = new_status
        application.save()

        if old_status != new_status:

            create_notification(
                recipient=application.applicant,
                message=f"Your application for {application.job.title} has been updated to: {new_status}."
            )

            if application.applicant.email:
                send_mail(
                    'Application Status Update - CareerConnect',
                    f"Your application for {application.job.title} has been updated to {new_status}.",
                    None,
                    [application.applicant.email],
                    fail_silently=True
                )

        messages.success(request, "Application status updated successfully.")

    return redirect('applications:recruiter_applications')

# RECRUITER: View candidate profile details
@login_required
@role_required('recruiter')
def candidate_details(request, application_id):

    if request.user.role != 'recruiter':
        return redirect('accounts:dashboard')

    application = get_object_or_404(
        Application.objects.select_related(
            'applicant',
            'job'
        ),
        id=application_id,
        job__recruiter=request.user
    )

    profile = getattr(
        application.applicant,
        'jobseekerprofile',
        None
    )

    context = {
        'application': application,
        'candidate': application.applicant,
        'profile': profile,
    }

    return render(
        request,
        'applications/candidate_details.html',
        context
    )