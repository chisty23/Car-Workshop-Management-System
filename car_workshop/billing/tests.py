from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from billing.models import Invoice, InvoiceLine
from customers.models import Customer
from jobcards.models import JobCard
from services.models import Service
from vehicles.models import Vehicle
from .models import Estimate


class BillingModelTests(TestCase):
	def setUp(self):
		self.receptionist = User.objects.create_user(username='recep', password='pass12345', role='receptionist')
		customer = Customer.objects.create(full_name='John Doe', phone_number='5551234')
		vehicle = Vehicle.objects.create(customer=customer, registration_number='ABC-123', brand='Toyota', model_name='Corolla')
		self.service = Service.objects.create(code='SVC-1', name='Oil Change', standard_price=50)
		self.jobcard = JobCard.objects.create(customer=customer, vehicle=vehicle, complaint='Noise', created_by=self.receptionist)
		self.customer = customer
		self.vehicle = vehicle
		self.invoice = Invoice.objects.create(job_card=self.jobcard, tax_amount=10)

	def test_invoice_line_recalculates_invoice_total(self):
		InvoiceLine.objects.create(invoice=self.invoice, line_type='service', description='Oil Change', quantity=2, unit_price=50, service=self.service)
		self.invoice.refresh_from_db()
		self.assertEqual(float(self.invoice.subtotal), 100.0)
		self.assertEqual(float(self.invoice.total_amount), 110.0)

	def test_estimate_calculation(self):
		estimate = Estimate.objects.create(
			customer=self.customer,
			vehicle=self.vehicle,
			parts_amount=20,
			labor_amount=30,
			discount_amount=10,
			tax_amount=5,
			created_by=self.receptionist,
		)
		estimate.services.add(self.service)
		estimate.recalculate_totals()
		estimate.save(update_fields=['subtotal', 'total'])
		self.assertEqual(float(estimate.subtotal), 100.0)
		self.assertEqual(float(estimate.total), 95.0)

	def test_estimate_approval_rejection_and_conversion(self):
		estimate = Estimate.objects.create(customer=self.customer, vehicle=self.vehicle, status=Estimate.STATUS_PENDING_APPROVAL, created_by=self.receptionist)
		estimate.services.add(self.service)
		self.client.login(username='recep', password='pass12345')

		approve_response = self.client.get(reverse('billing:estimate_approve', args=[estimate.pk]))
		self.assertEqual(approve_response.status_code, 302)
		estimate.refresh_from_db()
		self.assertEqual(estimate.status, Estimate.STATUS_APPROVED)

		reject_response = self.client.post(reverse('billing:estimate_reject', args=[estimate.pk]), {'reason': 'Customer declined'})
		self.assertEqual(reject_response.status_code, 302)
		estimate.refresh_from_db()
		self.assertEqual(estimate.status, Estimate.STATUS_REJECTED)

		estimate.status = Estimate.STATUS_APPROVED
		estimate.save(update_fields=['status', 'updated_at'])
		convert_response = self.client.get(reverse('billing:estimate_convert', args=[estimate.pk]))
		self.assertEqual(convert_response.status_code, 302)
		estimate.refresh_from_db()
		self.assertEqual(estimate.status, Estimate.STATUS_CONVERTED)
		self.assertIsNotNone(estimate.job_card_id)

	def test_invoice_payment_recording(self):
		InvoiceLine.objects.create(invoice=self.invoice, line_type='service', description='Oil Change', quantity=2, unit_price=50, service=self.service)
		self.invoice.refresh_from_db()
		self.assertEqual(float(self.invoice.total_amount), 110.0)

		self.client.login(username='recep', password='pass12345')
		response = self.client.post(reverse('billing:record_payment', args=[self.invoice.pk]), {
			'payment_amount': '50.00',
			'payment_method': 'cash',
			'payment_reference': 'CASH-001',
		})
		self.assertEqual(response.status_code, 302)
		self.invoice.refresh_from_db()
		self.assertEqual(float(self.invoice.amount_paid), 50.0)
		self.assertEqual(float(self.invoice.balance_due), 60.0)
		self.assertEqual(self.invoice.status, Invoice.STATUS_PARTIALLY_PAID)

		# Pay remaining balance
		self.client.post(reverse('billing:record_payment', args=[self.invoice.pk]), {
			'payment_amount': '60.00',
			'payment_method': 'card',
			'payment_reference': 'TXN-9988',
		})
		self.invoice.refresh_from_db()
		self.assertEqual(float(self.invoice.amount_paid), 110.0)
		self.assertEqual(float(self.invoice.balance_due), 0.0)
		self.assertEqual(self.invoice.status, Invoice.STATUS_PAID)

