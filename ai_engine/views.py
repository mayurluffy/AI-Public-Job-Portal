import csv
from pathlib import Path
from functools import lru_cache
from django.conf import settings
from accounts.decorators import role_required
import re
from pypdf import PdfReader
from django.shortcuts import render, redirect
from jobseekers.models import JobSeekerProfile
from jobs.models import Job
from .ml_engine import calculate_similarity


@lru_cache(maxsize=1)
def load_skill_catalog():

    skills = [
        'python', 'java', 'c', 'c++', 'django',
        'html', 'css', 'javascript', 'sql', 'mysql',
        'machine learning', 'deep learning',
        'data analysis', 'pandas', 'numpy',
        'scikit-learn', 'tensorflow', 'pytorch',
        'flask', 'git', 'github', 'react',
        'node.js', 'php', 'power bi', 'excel',
        'communication', 'problem solving'
    ]

    aliases = {
        'machine learning': ['ml'],
        'javascript': ['js'],
        'c++': ['cpp'],
        'scikit-learn': ['sklearn', 'scikit learn'],
        'node.js': ['nodejs', 'node js'],
        'power bi': ['powerbi'],
        'problem solving': ['problem-solving'],
        'communication': ['communication skills'],
        'deep learning': ['dl'],
    }

    csv_path = (
        Path(settings.BASE_DIR)
        / 'data'
        / 'skills'
        / 'skills_sample.csv'
    )

    try:
        with open(csv_path, 'r', encoding='utf-8-sig', newline='') as file:

            reader = csv.DictReader(file)

            for row in reader:

                standard = (
                    row.get('standard_skill') or ''
                ).strip().lower()

                if not standard:
                    continue

                if standard not in skills:
                    skills.append(standard)

                aliases.setdefault(standard, [])

                csv_aliases = (
                    row.get('aliases') or ''
                ).split(';')

                for alias in csv_aliases:

                    alias = alias.strip().lower()

                    if alias and alias not in aliases[standard]:
                        aliases[standard].append(alias)

    except FileNotFoundError:
        print("Skills CSV not found. Using built-in skills.")

    return skills, aliases


SKILLS, SKILL_ALIASES = load_skill_catalog()


def extract_text(pdf_file):

    reader = PdfReader(pdf_file)

    text = ''

    for page in reader.pages:
        text += page.extract_text() or ''

    return text



def detect_skills(text):

    text = text.lower()
    found_skills = []

    for skill in SKILLS:

        patterns = [skill]
        patterns.extend(SKILL_ALIASES.get(skill, []))

        for pattern_text in patterns:

            pattern = (
                r'(?<!\w)' +
                re.escape(pattern_text.lower()) +
                r'(?!\w)'
            )

            if skill == 'c':
                pattern = r'(?<!\w)c(?!\w|\s*\+\+)'

            if re.search(pattern, text):
                found_skills.append(skill)
                break

    return found_skills


def normalize_skill(skill):

    skill = skill.strip().lower()

    for standard_name, skill_aliases in SKILL_ALIASES.items():

        if skill == standard_name or skill in skill_aliases:
            return standard_name

    return skill


@role_required('jobseeker')
def analyze_resume(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    profile, created = JobSeekerProfile.objects.get_or_create(
        user=request.user
    )

    error = None
    resume_text = ''

    if request.method == 'POST' and request.FILES.get('resume'):

        resume = request.FILES['resume']

        if not resume.name.lower().endswith('.pdf'):
            error = 'Please upload a PDF resume.'

        elif resume.size > 5 * 1024 * 1024:
            error = 'Resume size must be less than 5 MB.'

        else:
            try:
                text = extract_text(resume)
                resume_text = text

                if not text.strip():
                    error = 'No readable text found. Please upload a text-based PDF.'

                else:
                    found_skills = detect_skills(text)

                    profile.resume = resume
                    profile.skills = ', '.join(found_skills)
                    profile.save()

            except Exception:
                error = 'Could not read this PDF. Please upload another PDF.'

    # Load saved resume text when opening or refreshing the page
    if not resume_text.strip() and profile.resume:
        try:
            with profile.resume.open('rb') as saved_resume:
                resume_text = extract_text(saved_resume)
        except Exception:
            resume_text = ''

    # IMPORTANT: Keep skills outside the POST condition
    skills = [
        normalize_skill(skill)
        for skill in (profile.skills or '').split(',')
        if skill.strip()
    ]

    jobs = Job.objects.filter(is_active=True)

    recommendations = []

    for job in jobs:

        required_skills = list(dict.fromkeys(
            normalize_skill(skill)
            for skill in (job.required_skills or '').split(',')
            if skill.strip()
        ))

        matched = [
            skill for skill in required_skills
            if skill in skills
        ]

        missing = [
            skill for skill in required_skills
            if skill not in skills
        ]

        percentage = 0

        if required_skills:
            percentage = round(
                len(matched) / len(required_skills) * 100
            )

        
        similarity_score = 0

        if resume_text.strip():

            job_text = (
                (job.required_skills or '') + ' ' +
                (job.requirements or '') + ' ' +
                (job.description or '')
            )

            similarity_score = calculate_similarity(
                resume_text,
                job_text
            )

            # Resume available: 70% skill match + 30% ML similarity
            combined_score = round(
                (percentage * 0.70) +
                (similarity_score * 0.30),
                2
            )

        else:
            # Resume unavailable: use skill match alone
            combined_score = percentage
            
        # Classify the final combined score.
        if combined_score >= 80:
            match_label = 'Excellent Match'
        elif combined_score >= 60:
            match_label = 'Good Match'
        elif combined_score >= 40:
            match_label = 'Moderate Match'
        else:
            match_label = 'Low Match'

        recommendations.append({
            'job': job,
            'matched': matched,
            'missing': missing,
            'percentage': percentage,
            'similarity_score': similarity_score,
            'combined_score': combined_score,
            'match_label': match_label,
        })

    recommendations.sort(
        key=lambda item: item['combined_score'],
        reverse=True
    )

    suggestions = []

    if not skills:
        suggestions.append(
            'Add relevant technical and professional skills to your resume.'
        )

    if len(skills) < 5:
        suggestions.append(
            'Include more relevant skills that demonstrate your abilities.'
        )

    if skills:
        suggestions.append(
            'Include practical projects that demonstrate your listed skills.'
        )

    if not recommendations:
        suggestions.append(
            'Check back later for active job opportunities.'
        )

    return render(
        request,
        'ai_engine/analyze_resume.html',
        {
            'profile': profile,
            'recommendations': recommendations,
            'suggestions': suggestions,
            'error': error,
        }
    )


@role_required('jobseeker')
def job_recommendations(request):

    if request.user.role != 'jobseeker':
        return redirect('accounts:dashboard')

    profile, created = JobSeekerProfile.objects.get_or_create(
        user=request.user
    )

    # Get jobseeker skills safely
    
    user_skills = [
        normalize_skill(skill)
        for skill in (profile.skills or '').split(',')
        if skill.strip()
    ]


    recommended_jobs = []

    # Get active jobs only
    jobs = Job.objects.filter(is_active=True)

    for job in jobs:

        job_text = (
            (job.required_skills or '') + ' ' +
            (job.requirements or '') + ' ' +
            (job.description or '')
        ).lower()

        # Detect standard skill names and aliases in the job description.
        job_detected_skills = set(detect_skills(job_text))
        matched_skills = [
            skill for skill in user_skills
            if skill in job_detected_skills
        ]

        # Calculate match percentage
        if user_skills:
            match_percentage = round(
                len(matched_skills) / len(user_skills) * 100
            )
        else:
            match_percentage = 0

        # Find required skills missing from the profile
        required_skills = list(dict.fromkeys(
            normalize_skill(skill)
            for skill in (job.required_skills or '').split(',')
            if skill.strip()
        ))

        missing_skills = [
            skill for skill in required_skills
            if skill not in user_skills
        ]

        # Add jobs having at least one matching skill
        if match_percentage > 0:

            recommended_jobs.append({
                'job': job,
                'matched_skills': matched_skills,
                'missing_skills': missing_skills,
                'match_percentage': match_percentage,
            })

    # Highest matching jobs first
    recommended_jobs.sort(
        key=lambda item: item['match_percentage'],
        reverse=True
    )

    context = {
        'recommended_jobs': recommended_jobs,
        'profile': profile,
    }

    return render(
        request,
        'ai_engine/job_recommendations.html',
        context
    )