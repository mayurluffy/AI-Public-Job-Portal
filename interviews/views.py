from accounts.decorators import role_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from applications.models import Application
from .models import Interview
from notifications.models import Notification
from django.core.mail import send_mail


@login_required
@role_required('recruiter')
def schedule_interview(request, application_id):

    if request.user.role != 'recruiter':
        return redirect('accounts:dashboard')

    application = get_object_or_404(
        Application,
        id=application_id,
        job__recruiter=request.user
    )

    if request.method == 'POST':

        interview_date = request.POST.get('interview_date')
        interview_time = request.POST.get('interview_time')
        interview_type = request.POST.get('interview_type')
        location_or_link = request.POST.get('location_or_link')
        instructions = request.POST.get('instructions')

        if not all([interview_date, interview_time, interview_type]):
            messages.error(request, "Please fill all required fields.")
            return redirect('interviews:schedule_interview', application_id=application.id)
        Interview.objects.create(
            application=application,
            interview_date=interview_date,
            interview_time=interview_time,
            interview_type=interview_type,
            location_or_link=location_or_link,
            instructions=instructions,
            created_by=request.user
        )
        Notification.objects.create(
    recipient=application.applicant,
    message=f"An interview has been scheduled for your application to {application.job.title} on {interview_date} at {interview_time}."
)

                # Send email notification to job seeker
        if application.applicant.email:

            subject = 'Interview Scheduled - CareerConnect'

            message = f"""
Hello {application.applicant.username},

Your interview has been scheduled.

Job: {application.job.title}
Company: {application.job.company_name}
Date: {interview_date}
Time: {interview_time}
Type: {interview_type}
Location/Link: {location_or_link}

Instructions:
{instructions}

Best of luck!

CareerConnect
"""

            try:
                send_mail(
                    subject,
                    message,
                    None,
                    [application.applicant.email],
                    fail_silently=True
                )
            except Exception:
                pass
            
        application.status = 'Interview Scheduled'
        application.save()

        messages.success(request, "Interview scheduled successfully!")

        return redirect('interviews:interview_list')

    return render(
        request,
        'interviews/schedule_interview.html',
        {'application': application}
    )


@login_required
def interview_list(request):

    if request.user.role == 'recruiter':

        interviews = Interview.objects.filter(
            created_by=request.user
        ).select_related(
            'application',
            'application__applicant',
            'application__job'
        ).order_by('interview_date', 'interview_time')

    elif request.user.role == 'jobseeker':

        interviews = Interview.objects.filter(
            application__applicant=request.user
        ).select_related(
            'application',
            'application__job'
        ).order_by('interview_date', 'interview_time')

    else:
        return redirect('accounts:dashboard')

    return render(
        request,
        'interviews/interview_list.html',
        {'interviews': interviews}
    )