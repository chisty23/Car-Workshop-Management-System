from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_number', 'appointment_date', 'appointment_time', 'customer', 'vehicle', 'status', 'assigned_mechanic')
    list_filter = ('status', 'appointment_date')
    search_fields = ('appointment_number', 'customer__full_name', 'vehicle__registration_number', 'reason')
