from accounts.decorators import role_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Company
from .forms import CompanyForm



@role_required('recruiter')
def company_profile(request):

    if request.user.role != 'recruiter':
        return redirect('accounts:dashboard')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    if request.method == 'POST':

        form = CompanyForm(
            request.POST,
            request.FILES,
            instance=company
        )

        if form.is_valid():
            new_company = form.save(commit=False)
            new_company.owner = request.user
            new_company.save()

            messages.success(request, "Company profile saved successfully!")
            return redirect('companies:view_company')

    else:
        form = CompanyForm(instance=company)

    return render(
        request,
        'companies/company_form.html',
        {'form': form}
    )


@role_required('recruiter')
def view_company(request):

    if request.user.role != 'recruiter':
        return redirect('accounts:dashboard')

    company = Company.objects.filter(
        owner=request.user
    ).first()

    return render(
        request,
        'companies/company_profile.html',
        {'company': company}
    )