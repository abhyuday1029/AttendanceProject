from django.contrib import admin
from .models import Student, Subject, Attendance


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'section', 'email')
    search_fields = ('student_id', 'name', 'section', 'email')
    list_filter = ('section',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'date', 'status')
    list_filter = ('status', 'subject', 'date')
    search_fields = ('student__name', 'student__student_id')
    date_hierarchy = 'date'
