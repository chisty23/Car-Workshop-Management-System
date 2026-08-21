from django.contrib import admin

from .models import ReportSnapshot


@admin.register(ReportSnapshot)
class ReportSnapshotAdmin(admin.ModelAdmin):
	list_display = ('title', 'revenue', 'completed_jobs', 'pending_jobs', 'low_stock_alerts', 'generated_at')
	search_fields = ('title',)

# Register your models here.
