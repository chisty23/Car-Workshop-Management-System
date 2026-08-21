from django.contrib import admin

from .models import Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
	list_display = ('registration_number', 'customer', 'brand', 'model_name', 'manufacture_year')
	search_fields = ('registration_number', 'brand', 'model_name', 'customer__full_name', 'customer__phone_number')
	list_filter = ('brand', 'fuel_type', 'manufacture_year')
