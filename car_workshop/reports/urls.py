from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_overview, name='dashboard'),
    path('reminders/', views.reminders_center, name='reminders_center'),
    path('overview-pdf/', views.project_overview_pdf, name='project_overview_pdf'),
]