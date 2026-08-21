from django.db import models


class Service(models.Model):
	code = models.CharField(max_length=20, unique=True, db_index=True)
	name = models.CharField(max_length=150)
	description = models.TextField(blank=True)
	standard_price = models.DecimalField(max_digits=10, decimal_places=2)
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return f"{self.code} - {self.name}"
