from accounts.decorators import role_required
from jobs.models import Job
from applications.models import Application
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import JobSeekerProfile
from .forms import JobSeekerProfileForm


@login_required
@role_required('jobseeker')
def profile_view(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    profile, created = JobSeekerProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = JobSeekerProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            return redirect('jobseekers:view_profile')
    else:
        form = JobSeekerProfileForm(instance=profile)

    return render(
        request,
        'jobseekers/profile_form.html',
        {'form': form}
    )


@login_required
@role_required('jobseeker')
def view_profile(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    profile, created = JobSeekerProfile.objects.get_or_create(
        user=request.user
    )

    return render(
        request,
        'jobseekers/profile.html',
        {'profile': profile}
    )
@login_required
@role_required('jobseeker')
def jobseeker_dashboard(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    profile, created = JobSeekerProfile.objects.get_or_create(
        user=request.user
    )

    # Profile completion
    profile_fields = [
        profile.profile_picture,
        profile.date_of_birth,
        profile.gender,
        profile.address,
        profile.city,
        profile.state,
        profile.qualification,
        profile.college,
        profile.graduation_year,
        profile.skills,
        profile.resume,
        profile.bio,
    ]

    completed_fields = sum(bool(field) for field in profile_fields)
    profile_completion = int(
        (completed_fields / len(profile_fields)) * 100
    )

    # Applications
    my_applications = Application.objects.filter(
        applicant=request.user
    ).select_related('job').order_by('-applied_at')

    total_applications = my_applications.count()

    pending_applications = my_applications.filter(
        status='Pending'
    ).count()

    shortlisted_applications = my_applications.filter(
        status='Shortlisted'
    ).count()

    rejected_applications = my_applications.filter(
        status='Rejected'
    ).count()

    # Recent active jobs
    recent_jobs = Job.objects.filter(
        is_active=True
    ).order_by('-created_at')[:5]

    # Skill-based job recommendations
    user_skills = [
        skill.strip().lower()
        for skill in profile.skills.split(',')
        if skill.strip()
    ]

    recommended_jobs = []

    if user_skills:
        active_jobs = Job.objects.filter(is_active=True)

        for job in active_jobs:
            job_skills = (
                job.required_skills + ' ' +
                job.requirements + ' ' +
                job.description
            ).lower()

            matched_skills = [
                skill for skill in user_skills
                if skill in job_skills
            ]

            if matched_skills:
                match_percentage = int(
                    (len(matched_skills) / len(user_skills)) * 100
                )

                recommended_jobs.append({
                    'job': job,
                    'matched_skills': matched_skills,
                    'match_percentage': match_percentage,
                })

    recommended_jobs.sort(
        key=lambda item: item['match_percentage'],
        reverse=True
    )

    recommended_jobs = recommended_jobs[:5]

    context = {
        'profile': profile,
        'profile_completion': profile_completion,
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'shortlisted_applications': shortlisted_applications,
        'rejected_applications': rejected_applications,
        'my_applications': my_applications[:5],
        'recent_jobs': recent_jobs,
        'recommended_jobs': recommended_jobs,
    }

    return render(
        request,
        'jobseekers/dashboard.html',
        context
    )