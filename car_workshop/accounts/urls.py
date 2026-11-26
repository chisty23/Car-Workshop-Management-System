from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('users/create/', views.staff_create, name='staff_create'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('demo-login/', views.demo_login, name='demo_login'),
    path('demo-login/<str:role>/', views.demo_login, name='demo_login_role'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/manager/', views.manager_dashboard, name='manager_dashboard'),
    path('dashboard/receptionist/', views.receptionist_dashboard, name='receptionist_dashboard'),
    path('dashboard/mechanic/', views.mechanic_dashboard, name='mechanic_dashboard'),
    path('dashboard/customer/', views.customer_dashboard, name='customer_dashboard'),
    path('portal/vehicles/', views.customer_vehicles, name='customer_vehicles'),
    path('portal/vehicles/add/', views.customer_vehicle_add, name='customer_vehicle_add'),
    path('portal/appointments/', views.customer_appointments, name='customer_appointments'),
    path('portal/appointments/book/', views.customer_book_appointment, name='customer_book_appointment'),
    path('portal/appointments/<int:pk>/cancel/', views.customer_appointment_cancel, name='customer_appointment_cancel'),
    path('portal/jobs/', views.customer_jobs, name='customer_jobs'),
    path('portal/jobs/request/', views.customer_request_job, name='customer_request_job'),
    path('portal/estimates/', views.customer_estimates, name='customer_estimates'),
    path('portal/estimates/request/', views.customer_request_estimate, name='customer_request_estimate'),
    path('portal/invoices/', views.customer_invoices, name='customer_invoices'),
    path('search-api/', views.global_search_api, name='search_api'),
]