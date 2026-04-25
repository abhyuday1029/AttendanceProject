from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add-student/', views.add_student, name='add_student'),
    path('students/', views.view_students, name='view_students'),
    path('edit-student/<int:pk>/', views.edit_student, name='edit_student'),
    path('delete-student/<int:pk>/', views.delete_student, name='delete_student'),
    path('mark/', views.mark_attendance, name='mark_attendance'),
    path('attendance/', views.view_attendance, name='view_attendance'),
    path('report/', views.report, name='report'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
]
