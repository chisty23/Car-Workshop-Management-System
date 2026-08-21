from django.db import models


class ReportSnapshot(models.Model):
	title = models.CharField(max_length=150)
	revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)
	completed_jobs = models.PositiveIntegerField(default=0)
	pending_jobs = models.PositiveIntegerField(default=0)
	low_stock_alerts = models.PositiveIntegerField(default=0)
	generated_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-generated_at']

	def __str__(self):
		return f"{self.title} ({self.generated_at:%Y-%m-%d %H:%M})"
