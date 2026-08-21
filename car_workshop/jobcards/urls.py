from django.urls import path

from . import views

app_name = 'jobcards'

urlpatterns = [
    path('', views.jobcard_list, name='dashboard'),
    path('kanban/', views.jobcard_kanban, name='kanban'),
    path('<int:pk>/kanban-update/', views.jobcard_kanban_update, name='kanban_update'),
    path('inspections/', views.inspection_list, name='inspection-list'),
    path('inspections/<int:pk>/print/', views.inspection_print, name='inspection_print'),
    path('create/', views.jobcard_create, name='create'),
    path('<int:pk>/edit/', views.jobcard_edit, name='edit'),
    path('<int:pk>/inspection/', views.jobcard_inspection, name='inspection'),
    path('<int:pk>/status/', views.jobcard_status_update, name='status-update'),
    path('<int:pk>/delete/', views.jobcard_delete, name='delete'),
    path('vehicles-by-customer/', views.vehicles_by_customer, name='vehicles_by_customer'),
]