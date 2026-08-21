from django.contrib import admin

from .models import JobCard, JobCardStatusLog


@admin.register(JobCard)
class JobCardAdmin(admin.ModelAdmin):
	list_display = ('job_number', 'customer', 'vehicle', 'assigned_mechanic', 'status', 'created_at')
	list_filter = ('status', 'created_at')
	search_fields = ('job_number', 'customer__full_name', 'vehicle__registration_number', 'assigned_mechanic__username')
	filter_horizontal = ('services',)


@admin.register(JobCardStatusLog)
class JobCardStatusLogAdmin(admin.ModelAdmin):
	list_display = ('job_card', 'old_status', 'new_status', 'changed_by', 'created_at')
	list_filter = ('old_status', 'new_status', 'created_at')
	search_fields = ('job_card__job_number', 'note', 'changed_by__username')
