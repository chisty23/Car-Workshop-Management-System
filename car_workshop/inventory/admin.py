from django.contrib import admin

from .models import Part, StockMovement


@admin.register(Part)
class PartAdmin(admin.ModelAdmin):
	list_display = ('part_number', 'name', 'quantity_on_hand', 'reorder_level', 'unit_cost', 'is_active')
	search_fields = ('part_number', 'name')
	list_filter = ('is_active',)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
	list_display = ('part', 'movement_type', 'quantity', 'recorded_by', 'created_at')
	list_filter = ('movement_type', 'created_at')
	search_fields = ('part__part_number', 'part__name', 'reference')
