from decimal import Decimal
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Sum
from django.utils import timezone

from customers.models import Customer
from services.models import Service
from vehicles.models import Vehicle


class Invoice(models.Model):
	STATUS_DRAFT = 'draft'
	STATUS_ISSUED = 'issued'
	STATUS_PARTIALLY_PAID = 'partially_paid'
	STATUS_PAID = 'paid'
	STATUS_VOID = 'void'

	STATUS_CHOICES = (
		(STATUS_DRAFT, 'Draft'),
		(STATUS_ISSUED, 'Issued'),
		(STATUS_PARTIALLY_PAID, 'Partially Paid'),
		(STATUS_PAID, 'Paid'),
		(STATUS_VOID, 'Void'),
	)

	METHOD_CASH = 'cash'
	METHOD_CARD = 'card'
	METHOD_BANK = 'bank_transfer'
	METHOD_MOBILE = 'mobile_banking'
	METHOD_OTHER = 'other'

	PAYMENT_METHOD_CHOICES = (
		(METHOD_CASH, 'Cash'),
		(METHOD_CARD, 'Credit / Debit Card'),
		(METHOD_BANK, 'Bank Transfer'),
		(METHOD_MOBILE, 'Mobile Banking'),
		(METHOD_OTHER, 'Other'),
	)

	invoice_number = models.CharField(max_length=30, unique=True, blank=True, db_index=True)
	job_card = models.OneToOneField('jobcards.JobCard', on_delete=models.PROTECT, related_name='invoice')
	subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	payment_method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES, blank=True, default=METHOD_CASH)
	payment_reference = models.CharField(max_length=100, blank=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
	notes = models.TextField(blank=True)
	issued_at = models.DateTimeField(auto_now_add=True)
	paid_at = models.DateTimeField(null=True, blank=True)

	class Meta:
		ordering = ['-issued_at']

	@property
	def balance_due(self):
		total = self.total_amount or Decimal('0.00')
		paid = self.amount_paid or Decimal('0.00')
		due = total - paid
		return due if due > 0 else Decimal('0.00')

	def recalculate_totals(self):
		totals = self.lines.aggregate(total=Sum('line_total'))
		self.subtotal = totals['total'] or Decimal('0.00')
		self.total_amount = self.subtotal + (self.tax_amount or Decimal('0.00'))
		if self.status != self.STATUS_VOID:
			if (self.amount_paid or 0) >= self.total_amount and self.total_amount > 0:
				self.status = self.STATUS_PAID
				if not self.paid_at:
					self.paid_at = timezone.now()
			elif (self.amount_paid or 0) > 0:
				self.status = self.STATUS_PARTIALLY_PAID
		super().save(update_fields=['subtotal', 'total_amount', 'status', 'paid_at'])

	def save(self, *args, **kwargs):
		if not self.invoice_number:
			self.invoice_number = f"INV-{uuid.uuid4().hex[:10].upper()}"
		self.total_amount = self.subtotal + self.tax_amount
		if self.status != self.STATUS_VOID:
			if self.amount_paid >= self.total_amount and self.total_amount > 0:
				self.status = self.STATUS_PAID
				if not self.paid_at:
					self.paid_at = timezone.now()
			elif self.amount_paid > 0:
				self.status = self.STATUS_PARTIALLY_PAID
		super().save(*args, **kwargs)

	def __str__(self):
		return self.invoice_number


class InvoiceLine(models.Model):
	LINE_SERVICE = 'service'
	LINE_PART = 'part'
	LINE_MANUAL = 'manual'

	LINE_CHOICES = (
		(LINE_SERVICE, 'Service'),
		(LINE_PART, 'Part'),
		(LINE_MANUAL, 'Manual'),
	)

	invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='lines')
	line_type = models.CharField(max_length=20, choices=LINE_CHOICES)
	description = models.CharField(max_length=255)
	quantity = models.PositiveIntegerField(default=1)
	unit_price = models.DecimalField(max_digits=10, decimal_places=2)
	line_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	service = models.ForeignKey('services.Service', on_delete=models.SET_NULL, null=True, blank=True)
	part = models.ForeignKey('inventory.Part', on_delete=models.SET_NULL, null=True, blank=True)

	class Meta:
		ordering = ['id']

	def save(self, *args, **kwargs):
		self.line_total = self.quantity * self.unit_price
		super().save(*args, **kwargs)
		self.invoice.recalculate_totals()

	def __str__(self):
		return f"{self.description} x {self.quantity}"


class Estimate(models.Model):
	STATUS_DRAFT = 'draft'
	STATUS_SENT = 'sent'
	STATUS_PENDING_APPROVAL = 'pending_approval'
	STATUS_APPROVED = 'approved'
	STATUS_REJECTED = 'rejected'
	STATUS_EXPIRED = 'expired'
	STATUS_CONVERTED = 'converted'

	STATUS_CHOICES = (
		(STATUS_DRAFT, 'Draft'),
		(STATUS_SENT, 'Sent'),
		(STATUS_PENDING_APPROVAL, 'Pending Approval'),
		(STATUS_APPROVED, 'Approved'),
		(STATUS_REJECTED, 'Rejected'),
		(STATUS_EXPIRED, 'Expired'),
		(STATUS_CONVERTED, 'Converted'),
	)

	estimate_number = models.CharField(max_length=30, unique=True, blank=True, db_index=True)
	customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='estimates')
	vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name='estimates')
	job_card = models.ForeignKey('jobcards.JobCard', on_delete=models.SET_NULL, null=True, blank=True, related_name='estimates')
	services = models.ManyToManyField(Service, blank=True, related_name='estimates')
	parts_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	labor_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
	notes = models.TextField(blank=True)
	validity_date = models.DateField(null=True, blank=True)
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True)
	created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_estimates')
	approved_at = models.DateTimeField(null=True, blank=True)
	rejection_reason = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-created_at']

	def recalculate_totals(self):
		service_total = self.services.aggregate(total=Sum('standard_price')).get('total') if self.pk else Decimal('0.00')
		service_total = Decimal(str(service_total or '0.00'))
		parts = Decimal(str(self.parts_amount or '0.00'))
		labor = Decimal(str(self.labor_amount or '0.00'))
		discount = Decimal(str(self.discount_amount or '0.00'))
		tax = Decimal(str(self.tax_amount or '0.00'))

		self.subtotal = service_total + parts + labor
		self.total = self.subtotal - discount + tax

	def save(self, *args, **kwargs):
		if not self.estimate_number:
			self.estimate_number = f"EST-{timezone.now():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}"
		self.recalculate_totals()
		super().save(*args, **kwargs)

	def __str__(self):
		return self.estimate_number
