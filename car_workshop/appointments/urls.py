from django.urls import path

from . import views

app_name = 'appointments'

urlpatterns = [
    path('', views.appointment_list, name='dashboard'),
    path('today/', views.today_appointments, name='today'),
    path('upcoming/', views.upcoming_appointments, name='upcoming'),
    path('create/', views.appointment_create, name='create'),
    path('<int:pk>/edit/', views.appointment_edit, name='edit'),
    path('<int:pk>/cancel/', views.appointment_cancel, name='cancel'),
    path('<int:pk>/check-in/', views.appointment_check_in, name='check_in'),
]
