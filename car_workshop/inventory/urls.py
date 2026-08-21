from django.urls import path

from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.inventory_overview, name='dashboard'),
    path('parts/catalog/', views.mechanic_parts_catalog, name='mechanic-parts'),
    path('parts/create/', views.part_create, name='create-part'),
    path('parts/<int:pk>/edit/', views.part_edit, name='edit-part'),
    path('parts/<int:pk>/delete/', views.part_delete, name='delete-part'),
    path('movements/', views.movement_list, name='movement-list'),
    path('movements/create/', views.movement_create, name='create-movement'),
    path('movements/<int:pk>/edit/', views.movement_edit, name='edit-movement'),
    path('movements/<int:pk>/delete/', views.movement_delete, name='delete-movement'),
]