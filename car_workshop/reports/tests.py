from django.test import TestCase

from billing.models import Invoice
from customers.models import Customer
from inventory.models import Part
from jobcards.models import JobCard
from services.models import Service
from vehicles.models import Vehicle


class ReportsModelTests(TestCase):
	def test_basic_report_sources(self):
		customer = Customer.objects.create(full_name='John Doe', phone_number='5551234')
		vehicle = Vehicle.objects.create(customer=customer, registration_number='ABC-123', brand='Toyota', model_name='Corolla')
		Service.objects.create(code='SVC-1', name='Oil Change', standard_price=50)
		jobcard = JobCard.objects.create(customer=customer, vehicle=vehicle, complaint='Noise')
		Invoice.objects.create(job_card=jobcard, status='paid', subtotal=50, tax_amount=5, total_amount=55)
		Part.objects.create(part_number='P-001', name='Brake Pad', quantity_on_hand=1, reorder_level=2, unit_cost=25)

		self.assertEqual(Customer.objects.count(), 1)
		self.assertEqual(Service.objects.count(), 1)
		self.assertEqual(JobCard.objects.count(), 1)
		self.assertEqual(Invoice.objects.count(), 1)
