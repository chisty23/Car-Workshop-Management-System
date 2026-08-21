from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='accounts:home', permanent=False)),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('customers/', include('customers.urls')),
    path('vehicles/', include('vehicles.urls')),
    path('services/', include('services.urls')),
    path('appointments/', include('appointments.urls')),
    path('jobcards/', include('jobcards.urls')),
    path('inventory/', include('inventory.urls')),
    path('billing/', include('billing.urls')),
    path('reports/', include('reports.urls')),
    path('chatbot/', include('chatbot.urls')),
]
