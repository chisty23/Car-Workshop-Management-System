import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from customers.models import Customer
from services.models import Service
from vehicles.models import Vehicle


class JobCard(models.Model):
	STATUS_PENDING = 'pending'
	STATUS_IN_PROGRESS = 'in_progress'
	STATUS_WAITING_PARTS = 'waiting_parts'
	STATUS_COMPLETED = 'completed'
	STATUS_DELIVERED = 'delivered'
	STATUS_CANCELLED = 'cancelled'

	STATUS_CHOICES = (
		(STATUS_PENDING, 'Pending'),
		(STATUS_IN_PROGRESS, 'In Progress'),
		(STATUS_WAITING_PARTS, 'Waiting for Parts'),
		(STATUS_COMPLETED, 'Completed'),
		(STATUS_DELIVERED, 'Delivered'),
		(STATUS_CANCELLED, 'Cancelled'),
	)

	BAY_CHOICES = (
		('unassigned', 'Unassigned'),
		('bay_1', 'Bay 1 - General Repair'),
		('bay_2', 'Bay 2 - Fast Service'),
		('bay_3', 'Bay 3 - Electrical'),
		('lift_a', 'Lift A - Alignment & Suspension'),
		('lift_b', 'Lift B - Heavy Repair'),
		('wash_bay', 'Wash & Detail Bay'),
	)

	job_number = models.CharField(max_length=30, unique=True, blank=True, db_index=True)
	customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='jobcards')
	vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name='jobcards')
	assigned_mechanic = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='assigned_jobcards',
	)
	created_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='created_jobcards',
	)
	services = models.ManyToManyField(Service, blank=True, related_name='jobcards')
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
	bay_number = models.CharField(max_length=30, choices=BAY_CHOICES, default='unassigned')
	labor_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
	complaint = models.TextField()
	diagnosis = models.TextField(blank=True)
	work_notes = models.TextField(blank=True)
	estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	estimated_delivery = models.DateField(null=True, blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-created_at']

	@property
	def has_inspection(self):
		return hasattr(self, 'inspection') and self.inspection is not None

	@property
	def customer_friendly_update(self):
		from .ai_translator import translate_mechanic_notes
		return translate_mechanic_notes(self.work_notes or self.diagnosis, self.complaint)

	def clean(self):
		if self.customer_id and self.vehicle_id and self.vehicle.customer_id != self.customer_id:
			raise ValidationError({'vehicle': 'Selected vehicle does not belong to the selected customer.'})

	def save(self, *args, **kwargs):
		if not self.job_number:
			self.job_number = f"JC-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
		super().save(*args, **kwargs)

	def __str__(self):
		return f"{self.job_number} - {self.customer}"


class JobCardStatusLog(models.Model):
	job_card = models.ForeignKey(JobCard, on_delete=models.CASCADE, related_name='status_logs')
	old_status = models.CharField(max_length=20, choices=JobCard.STATUS_CHOICES)
	new_status = models.CharField(max_length=20, choices=JobCard.STATUS_CHOICES)
	note = models.TextField(blank=True)
	changed_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='jobcard_status_changes',
	)
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ['-created_at']

	def __str__(self):
		return f"{self.job_card.job_number}: {self.old_status} -> {self.new_status}"


class Inspection(models.Model):
	ITEM_GOOD = 'good'
	ITEM_WARNING = 'warning'
	ITEM_CRITICAL = 'critical'
	ITEM_NOT_CHECKED = 'not_checked'

	ITEM_CHOICES = (
		(ITEM_GOOD, 'Good'),
		(ITEM_WARNING, 'Warning'),
		(ITEM_CRITICAL, 'Critical'),
		(ITEM_NOT_CHECKED, 'Not Checked'),
	)

	job_card = models.OneToOneField(JobCard, on_delete=models.CASCADE, related_name='inspection')
	inspected_by = models.ForeignKey(
		settings.AUTH_USER_MODEL,
		on_delete=models.SET_NULL,
		null=True,
		blank=True,
		related_name='inspections',
	)
	inspection_date = models.DateField(default=timezone.localdate)
	odometer = models.PositiveIntegerField(null=True, blank=True)
	general_summary = models.TextField(blank=True)
	mechanic_notes = models.TextField(blank=True)
	inspection_photo = models.FileField(upload_to='inspections/', null=True, blank=True)

	engine_oil = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	coolant = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	brake_fluid = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	battery = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	brakes = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	tires = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	lights = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	suspension = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	steering = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	air_filter = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	transmission = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	exterior = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)
	interior = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_NOT_CHECKED)

	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-inspection_date', '-created_at']

	def __str__(self):
		return f"Inspection - {self.job_card.job_number}"
