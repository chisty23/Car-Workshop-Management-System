from django.urls import path

from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.billing_overview, name='dashboard'),
    path('estimates/', views.estimate_list, name='estimate_dashboard'),
    path('estimates/create/', views.estimate_create, name='estimate_create'),
    path('estimates/<int:pk>/edit/', views.estimate_edit, name='estimate_edit'),
    path('estimates/<int:pk>/print/', views.estimate_print, name='estimate_print'),
    path('estimates/<int:pk>/approve/', views.estimate_approve, name='estimate_approve'),
    path('estimates/<int:pk>/reject/', views.estimate_reject, name='estimate_reject'),
    path('estimates/<int:pk>/convert/', views.estimate_convert, name='estimate_convert'),
    path('estimates/<int:pk>/delete/', views.estimate_delete, name='estimate_delete'),
    path('create/', views.invoice_create, name='create'),
    path('<int:pk>/edit/', views.invoice_edit, name='edit'),
    path('<int:pk>/print/', views.invoice_print, name='invoice_print'),
    path('<int:pk>/print-receipt/', views.invoice_print, name='print'),
    path('<int:pk>/pay/', views.record_payment, name='record_payment'),
    path('<int:pk>/delete/', views.invoice_delete, name='delete'),
    path('customer-resources/', views.estimate_customer_resources, name='customer_resources'),
]