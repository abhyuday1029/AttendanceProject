import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from .models import Student, Subject, Attendance
from datetime import date


def get_report_data(subject_id=None):
    students = Student.objects.all()
    report_data = []
    for student in students:
        qs = Attendance.objects.filter(student=student)
        if subject_id:
            qs = qs.filter(subject_id=subject_id)
        total   = qs.count()
        present = qs.filter(status='Present').count()
        absent  = total - present
        pct     = round(present / total * 100, 1) if total > 0 else 0
        report_data.append({'student': student, 'total': total, 'present': present, 'absent': absent, 'percentage': pct})
    return report_data


@login_required(login_url='login')
def index(request):
    today          = date.today()
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    today_records  = Attendance.objects.filter(date=today).select_related('student', 'subject')
    present_today  = today_records.filter(status='Present').count()
    absent_today   = today_records.filter(status='Absent').count()
    total_today    = today_records.count()
    attendance_pct = round(present_today / total_today * 100) if total_today > 0 else 0
    return render(request, 'index.html', {
        'total_students': total_students, 'total_subjects': total_subjects,
        'present_today': present_today, 'absent_today': absent_today,
        'attendance_pct': attendance_pct, 'today_records': today_records,
        'today': today, 'report_data': get_report_data(),
    })


@login_required(login_url='login')
def add_student(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        name       = request.POST.get('name', '').strip()
        section    = request.POST.get('section', '').strip()
        email      = request.POST.get('email', '').strip()
        if not student_id or not name or not section:
            messages.error(request, 'Student ID, Name, and Section are required.')
            return render(request, 'add_student.html', {'post': request.POST})
        if Student.objects.filter(student_id=student_id).exists():
            messages.error(request, f'Student ID "{student_id}" already exists.')
            return render(request, 'add_student.html', {'post': request.POST})
        Student.objects.create(student_id=student_id, name=name, section=section, email=email)
        messages.success(request, f'Student {name} added successfully!')
        return redirect('view_students')
    return render(request, 'add_student.html')


@login_required(login_url='login')
def view_students(request):
    query    = request.GET.get('q', '').strip()
    students = Student.objects.all()
    if query:
        students = (
            Student.objects.filter(name__icontains=query) |
            Student.objects.filter(student_id__icontains=query) |
            Student.objects.filter(section__icontains=query)
        ).distinct()
    return render(request, 'view_students.html', {'students': students, 'report_data': get_report_data(), 'query': query})


@login_required(login_url='login')
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student_id = request.POST.get('student_id', '').strip()
        name       = request.POST.get('name', '').strip()
        section    = request.POST.get('section', '').strip()
        email      = request.POST.get('email', '').strip()
        if not student_id or not name or not section:
            messages.error(request, 'Student ID, Name, and Section are required.')
            return render(request, 'edit_student.html', {'student': student})
        if Student.objects.filter(student_id=student_id).exclude(pk=pk).exists():
            messages.error(request, f'Student ID "{student_id}" is already taken.')
            return render(request, 'edit_student.html', {'student': student})
        student.student_id = student_id; student.name = name
        student.section = section; student.email = email
        student.save()
        messages.success(request, f'{student.name} updated successfully!')
        return redirect('view_students')
    return render(request, 'edit_student.html', {'student': student})


@login_required(login_url='login')
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.name
        student.delete()
        messages.success(request, f'{name} deleted successfully!')
        return redirect('view_students')
    return render(request, 'confirm_delete.html', {'student': student})


@login_required(login_url='login')
def mark_attendance(request):
    students  = Student.objects.all().order_by('name')
    subjects  = Subject.objects.all()
    today_str = str(date.today())
    selected_subject = (
        request.GET.get('subject') or request.POST.get('subject') or
        (str(subjects.first().id) if subjects.exists() else '')
    )
    selected_date = request.GET.get('date') or request.POST.get('date') or today_str
    existing_status = {}
    if selected_subject and selected_date:
        for e in Attendance.objects.filter(subject_id=selected_subject, date=selected_date):
            existing_status[e.student_id] = e.status
    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        att_date   = request.POST.get('date')
        if not subject_id:
            messages.error(request, 'Please select a subject.')
        elif not att_date:
            messages.error(request, 'Please select a date.')
        else:
            subject = get_object_or_404(Subject, id=subject_id)
            for student in students:
                status = request.POST.get(f'status_{student.id}', 'Absent')
                if status not in ('Present', 'Absent'):
                    status = 'Absent'
                Attendance.objects.update_or_create(
                    student=student, subject=subject, date=att_date,
                    defaults={'status': status},
                )
            messages.success(request, f'Attendance saved for {subject.name} on {att_date}!')
            return redirect('view_attendance')
    existing_status_json = json.dumps({str(k): v for k, v in existing_status.items()})
    return render(request, 'mark_attendance.html', {
        'students': students, 'subjects': subjects,
        'selected_subject': str(selected_subject), 'selected_date': selected_date,
        'existing_status': existing_status, 'existing_status_json': existing_status_json,
        'today': today_str,
    })


@login_required(login_url='login')
def view_attendance(request):
    subjects         = Subject.objects.all()
    selected_date    = request.GET.get('date', '')
    selected_subject = request.GET.get('subject', '')
    records = Attendance.objects.all().select_related('student', 'subject').order_by('-date')
    if selected_date:
        records = records.filter(date=selected_date)
    if selected_subject:
        records = records.filter(subject_id=selected_subject)
    present_count = records.filter(status='Present').count()
    absent_count  = records.filter(status='Absent').count()
    total         = records.count()
    day_pct       = round(present_count / total * 100) if total > 0 else 0
    return render(request, 'view_attendance.html', {
        'records': records, 'subjects': subjects,
        'selected_date': selected_date, 'selected_subject': selected_subject,
        'present_count': present_count, 'absent_count': absent_count,
        'day_pct': day_pct, 'total': total,
    })


@login_required(login_url='login')
def report(request):
    selected_subject = request.GET.get('subject', '')
    subjects = Subject.objects.all()
    data = get_report_data(subject_id=selected_subject if selected_subject else None)
    return render(request, 'report.html', {
        'report_data': data, 'subjects': subjects, 'selected_subject': selected_subject,
    })


def login(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            next_url = request.POST.get('next') or request.GET.get('next') or 'index'
            return redirect(next_url)
        messages.error(request, 'Invalid username or password. Please try again.')
    return render(request, 'login.html', {'next': request.GET.get('next', '')})


@login_required(login_url='login')
def logout(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')
