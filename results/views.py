import pandas as pd
import weasyprint
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string

from .forms import CheckResultForm, UploadResultsForm
from .models import Result, Semester, Student, Subject


def index(request):
    semesters = Semester.objects.order_by('-id')
    return render(request, 'index.html', {'semesters': semesters})


def staff_member_required(view_func):
    return user_passes_test(lambda user: user.is_active and user.is_staff)(view_func)


@staff_member_required
def upload_results(request):
    if request.method == 'POST':
        form = UploadResultsForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                df = pd.read_excel(request.FILES['file'])
                required = {'Htno', 'Semester', 'Subcode', 'Subname', 'Internalmarks', 'Grade', 'Credits'}
                missing = required.difference(df.columns)
                if missing:
                    raise ValueError('Missing required Excel columns')
                regulation = form.cleaned_data['regulation']
                branch = form.cleaned_data['branch']
                with transaction.atomic():
                    for _, row in df.iterrows():
                        semester, _ = Semester.objects.get_or_create(
                            name=str(row['Semester']).strip(), regulation=regulation
                        )
                        student, _ = Student.objects.get_or_create(
                            roll_number=str(row['Htno']).strip(),
                            defaults={'branch': branch},
                        )
                        subject, _ = Subject.objects.get_or_create(
                            code=str(row['Subcode']).strip(),
                            name=str(row['Subname']).strip(),
                            semester=semester,
                        )
                        Result.objects.update_or_create(
                            student=student, subject=subject, semester=semester,
                            defaults={
                                'grade': str(row['Grade']).strip(),
                                'credits': float(row['Credits']),
                                'internal_marks': int(float(row['Internalmarks'])),
                            },
                        )
                messages.success(request, 'All results uploaded successfully.')
            except Exception:
                messages.error(request, 'Upload failed. Check the Excel format and try again.')
            return redirect('upload_results')
    else:
        form = UploadResultsForm()
    return render(request, 'upload.html', {'form': form})


def check_result(request, semester_id):
    semester = get_object_or_404(Semester, id=semester_id)
    error = None
    student = None
    results = Result.objects.none()
    total_credits = 0
    if request.method == 'POST':
        request.session.pop(f'result_access_{semester.id}', None)
        form = CheckResultForm(request.POST)
        if form.is_valid():
            roll_number = form.cleaned_data['roll_number'].strip()
            student = Student.objects.filter(roll_number=roll_number).first()
            if student is None:
                error = 'Student not found.'
            else:
                results = Result.objects.filter(
                    student=student, semester=semester
                ).select_related('subject')
                if results.exists():
                    total_credits = sum(result.credits for result in results)
                    request.session[f'result_access_{semester.id}'] = student.roll_number
                else:
                    student = None
                    error = 'No results found for this student in the selected semester.'
        else:
            error = 'Invalid captcha or input.'
    else:
        form = CheckResultForm()
    return render(request, 'check_result.html', {
        'semester': semester, 'form': form, 'student': student,
        'results': results, 'total_credits': total_credits, 'error': error,
    })


def download_pdf(request, roll_number, semester_id):
    semester = get_object_or_404(Semester, id=semester_id)
    if request.session.get(f'result_access_{semester.id}') != roll_number:
        return HttpResponseForbidden(
            'Please verify your roll number and CAPTCHA before downloading results.'
        )
    student = get_object_or_404(Student, roll_number=roll_number)
    results = Result.objects.filter(
        student=student, semester=semester
    ).select_related('subject')
    if not results.exists():
        return HttpResponseForbidden('No results are available for this request.')
    html = render_to_string(
        'pdf_template.html',
        {'student': student, 'semester': semester, 'results': results},
        request=request,
    )
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{roll_number}_{semester.id}.pdf"'
    weasyprint.HTML(string=html, base_url=request.build_absolute_uri('/')).write_pdf(response)
    return response


def admin_login(request):
    if request.method == 'POST':
        user = authenticate(
            request, username=request.POST.get('username', ''),
            password=request.POST.get('password', ''),
        )
        if user is not None and user.is_active and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'admin_login.html')


@staff_member_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')


@login_required
def admin_logout(request):
    logout(request)
    return redirect('admin_login')
