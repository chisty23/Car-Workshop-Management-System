from django.conf import settings
from django.db import models
from django.db.models import F


class Part(models.Model):
	part_number = models.CharField(max_length=50, unique=True, db_index=True)
	name = models.CharField(max_length=150)
	description = models.TextField(blank=True)
	quantity_on_hand = models.PositiveIntegerField(default=0)
	reorder_level = models.PositiveIntegerField(default=0)
	unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
	is_active = models.BooleanField(default=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['name']

	def __str__(self):
		return f"{self.part_number} - {self.name}"


class StockMovement(models.Model):
	MOVEMENT_IN = 'in'
	MOVEMENT_OUT = 'out'
	MOVEMENT_ADJUSTMENT = 'adjustment'

	MOVEMENT_CHOICES = (
		(MOVEMENT_IN, 'Stock In'),
		(MOVEMENT_OUT, 'Stock Out'),
		(MOVEMENT_ADJUSTMENT, 'Adjustment'),
	)

	part = models.ForeignKey(Part, on_delete=models.CASCADE, related_name='movements')
	movement_type = models.CharField(max_length=20, choices=MOVEMENT_CHOICES)
	quantity = models.PositiveIntegerField()
	reference = models.CharField(max_length=100, blank=True)
	notes = models.TextField(blank=True)
	recorded_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='stock_movements',
	)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def save(self, *args, **kwargs):
		is_new = self._state.adding
		super().save(*args, **kwargs)
		if is_new:
			delta = self.quantity if self.movement_type in {self.MOVEMENT_IN, self.MOVEMENT_ADJUSTMENT} else -self.quantity
			Part.objects.filter(pk=self.part_id).update(quantity_on_hand=F('quantity_on_hand') + delta)

	def __str__(self):
		return f"{self.get_movement_type_display()} - {self.part} ({self.quantity})"
