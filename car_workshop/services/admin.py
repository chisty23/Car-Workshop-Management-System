from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
	list_display = ('code', 'name', 'standard_price', 'is_active')
	search_fields = ('code', 'name', 'description')
	list_filter = ('is_active',)
