from django.urls import path

from . import views

app_name = 'vehicles'

urlpatterns = [
    path('', views.vehicle_list, name='dashboard'),
    path('create/', views.vehicle_create, name='create'),
    path('<int:pk>/edit/', views.vehicle_edit, name='edit'),
    path('<int:pk>/delete/', views.vehicle_delete, name='delete'),
    path('<int:pk>/history/', views.vehicle_history, name='history'),
]