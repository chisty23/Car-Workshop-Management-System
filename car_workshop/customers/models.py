from django.db import models
from django.conf import settings


class Customer(models.Model):
	portal_user = models.OneToOneField(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='customer_profile',
	)
	full_name = models.CharField(max_length=255, db_index=True)
	phone_number = models.CharField(max_length=20, db_index=True)
	email = models.EmailField(blank=True)
	address = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['full_name']
		indexes = [
			models.Index(fields=['phone_number']),
			models.Index(fields=['full_name']),
		]

	def __str__(self):
		return f"{self.full_name} ({self.phone_number})"
