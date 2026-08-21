from django.db import models

from customers.models import Customer


class Vehicle(models.Model):
	FUEL_CHOICES = (
		('petrol', 'Petrol'),
		('diesel', 'Diesel'),
		('hybrid', 'Hybrid'),
		('electric', 'Electric'),
		('other', 'Other'),
	)

	customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='vehicles')
	registration_number = models.CharField(max_length=30, unique=True, db_index=True)
	brand = models.CharField(max_length=100)
	model_name = models.CharField(max_length=100)
	manufacture_year = models.PositiveIntegerField(null=True, blank=True)
	engine_number = models.CharField(max_length=100, blank=True)
	chassis_number = models.CharField(max_length=100, blank=True)
	color = models.CharField(max_length=50, blank=True)
	fuel_type = models.CharField(max_length=20, choices=FUEL_CHOICES, default='other')
	notes = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['registration_number']

	@property
	def health_score_data(self):
		from .health_score import calculate_vehicle_health_score
		return calculate_vehicle_health_score(self)

	def __str__(self):
		return f"{self.registration_number} - {self.brand} {self.model_name}"
