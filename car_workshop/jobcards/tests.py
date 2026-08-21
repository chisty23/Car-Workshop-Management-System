from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.models import User
from customers.models import Customer
from services.models import Service
from vehicles.models import Vehicle

from .models import Inspection, JobCard, JobCardStatusLog


class JobCardModelTests(TestCase):
	def setUp(self):
		self.customer = Customer.objects.create(full_name='John Doe', phone_number='5551234')
		self.other_customer = Customer.objects.create(full_name='Jane Roe', phone_number='5555678')
		self.vehicle = Vehicle.objects.create(
			customer=self.customer,
			registration_number='ABC-123',
			brand='Toyota',
			model_name='Corolla',
		)
		self.mechanic = User.objects.create_user(username='mech1', password='pass12345', role='mechanic')

	def test_jobcard_clean_rejects_mismatched_vehicle_customer(self):
		jobcard = JobCard(customer=self.other_customer, vehicle=self.vehicle, complaint='Noise')
		with self.assertRaises(ValidationError):
			jobcard.full_clean()

	def test_status_log_string(self):
		jobcard = JobCard.objects.create(customer=self.customer, vehicle=self.vehicle, complaint='Noise', assigned_mechanic=self.mechanic)
		log = JobCardStatusLog.objects.create(job_card=jobcard, old_status='pending', new_status='in_progress', changed_by=self.mechanic)
		self.assertIn('pending -> in_progress', str(log))

	def test_inspection_jobcard_relationship(self):
		jobcard = JobCard.objects.create(customer=self.customer, vehicle=self.vehicle, complaint='Vibration', assigned_mechanic=self.mechanic)
		inspection = Inspection.objects.create(job_card=jobcard, inspected_by=self.mechanic, engine_oil=Inspection.ITEM_WARNING)
		self.assertEqual(inspection.job_card, jobcard)
		self.assertEqual(inspection.engine_oil, Inspection.ITEM_WARNING)

	def test_mechanic_cannot_open_unassigned_inspection(self):
		other_mechanic = User.objects.create_user(username='mech2', password='pass12345', role='mechanic')
		jobcard = JobCard.objects.create(customer=self.customer, vehicle=self.vehicle, complaint='Noise', assigned_mechanic=other_mechanic)
		self.client.login(username='mech1', password='pass12345')
		response = self.client.get(f'/jobcards/{jobcard.pk}/inspection/')
		self.assertEqual(response.status_code, 302)

	def test_kanban_board_and_update_api(self):
		jobcard = JobCard.objects.create(customer=self.customer, vehicle=self.vehicle, complaint='Brake check', assigned_mechanic=self.mechanic)
		self.client.login(username='mech1', password='pass12345')

		# Access Kanban Board
		response = self.client.get('/jobcards/kanban/')
		self.assertEqual(response.status_code, 200)

		# Drag-and-Drop update API call
		api_response = self.client.post(
			f'/jobcards/{jobcard.pk}/kanban-update/',
			data='{"status": "in_progress"}',
			content_type='application/json',
		)
		self.assertEqual(api_response.status_code, 200)
		jobcard.refresh_from_db()
		self.assertEqual(jobcard.status, 'in_progress')
		self.assertTrue(JobCardStatusLog.objects.filter(job_card=jobcard, new_status='in_progress').exists())

