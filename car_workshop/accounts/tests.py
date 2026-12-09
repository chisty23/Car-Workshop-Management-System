from django.test import TestCase
from django.urls import reverse

from customers.models import Customer
from vehicles.models import Vehicle

from .models import User


class AccountSignupTests(TestCase):
	def test_signup_creates_user(self):
		response = self.client.post(
			reverse('accounts:signup'),
			{
				'username': 'newuser',
				'first_name': 'New',
				'last_name': 'User',
				'email': 'newuser@example.com',
				'role': 'receptionist',
				'password1': 'StrongPass123!',
				'password2': 'StrongPass123!',
			},
			follow=True,
		)

		self.assertEqual(response.status_code, 200)
		self.assertTrue(User.objects.filter(username='newuser').exists())


class CustomerPortalIsolationTests(TestCase):
	def setUp(self):
		self.customer_user_1 = User.objects.create_user(username='cust1', password='pass12345', role='customer')
		self.customer_user_2 = User.objects.create_user(username='cust2', password='pass12345', role='customer')
		self.customer_1 = Customer.objects.create(full_name='Customer One', phone_number='100', portal_user=self.customer_user_1)
		self.customer_2 = Customer.objects.create(full_name='Customer Two', phone_number='200', portal_user=self.customer_user_2)
		Vehicle.objects.create(customer=self.customer_1, registration_number='AAA-101', brand='Toyota', model_name='Aqua')
		Vehicle.objects.create(customer=self.customer_2, registration_number='BBB-202', brand='Honda', model_name='Civic')

	def test_customer_sees_only_own_vehicles(self):
		self.client.login(username='cust1', password='pass12345')
		response = self.client.get(reverse('accounts:customer_vehicles'))
		self.assertContains(response, 'AAA-101')
		self.assertNotContains(response, 'BBB-202')


class GlobalSearchApiTests(TestCase):
	def setUp(self):
		self.user = User.objects.create_user(username='staff_user', password='pass12345', role='manager')
		self.customer = Customer.objects.create(full_name='Alice Smith', phone_number='5551234')
		Vehicle.objects.create(customer=self.customer, registration_number='XYZ-999', brand='Nissan', model_name='Leaf')

	def test_global_search_returns_json_matches(self):
		self.client.login(username='staff_user', password='pass12345')
		response = self.client.get(reverse('accounts:search_api') + '?q=Alice')
		self.assertEqual(response.status_code, 200)
		data = response.json()
		self.assertTrue(any(item['title'] == 'Alice Smith' for item in data['results']))

		response2 = self.client.get(reverse('accounts:search_api') + '?q=XYZ')
		self.assertEqual(response2.status_code, 200)
		data2 = response2.json()
		self.assertTrue(any('XYZ-999' in item['title'] for item in data2['results']))


class StakeholderDashboardTests(TestCase):
	def setUp(self):
		self.admin = User.objects.create_user(username='admin1', password='pass', role='admin')
		self.manager = User.objects.create_user(username='mgr1', password='pass', role='manager')
		self.receptionist = User.objects.create_user(username='rec1', password='pass', role='receptionist')
		self.mechanic = User.objects.create_user(username='mech1', password='pass', role='mechanic')

	def test_admin_dashboard_renders_control_center(self):
		self.client.login(username='admin1', password='pass')
		res = self.client.get(reverse('accounts:admin_dashboard'))
		self.assertEqual(res.status_code, 200)
		self.assertContains(res, 'System Admin Dashboard')

	def test_manager_dashboard_renders_operations_hub(self):
		self.client.login(username='mgr1', password='pass')
		res = self.client.get(reverse('accounts:manager_dashboard'))
		self.assertEqual(res.status_code, 200)
		self.assertContains(res, 'Manager Operations Hub')

	def test_receptionist_dashboard_renders_express_intake(self):
		self.client.login(username='rec1', password='pass')
		res = self.client.get(reverse('accounts:receptionist_dashboard'))
		self.assertEqual(res.status_code, 200)
		self.assertContains(res, 'Receptionist Customer Intake Console')

	def test_mechanic_dashboard_renders_bay_console(self):
		self.client.login(username='mech1', password='pass')
		res = self.client.get(reverse('accounts:mechanic_dashboard'))
		self.assertEqual(res.status_code, 200)
		self.assertContains(res, 'Mechanic Bay Console')

	def test_new_customer_signup_and_dashboard_access(self):
		cust_user = User.objects.create_user(username='newcust', password='pass12345', role='customer')
		self.client.login(username='newcust', password='pass12345')
		res = self.client.get(reverse('accounts:customer_dashboard'))
		self.assertEqual(res.status_code, 200)
		self.assertContains(res, 'Customer Self-Service')

	def test_admin_staff_create_success(self):
		self.client.login(username='admin1', password='pass')
		response = self.client.post(
			reverse('accounts:staff_create'),
			{
				'username': 'new_mech',
				'first_name': 'Tech',
				'last_name': 'One',
				'email': 'tech@workshop.local',
				'role': 'mechanic',
				'password1': 'StrongPass123!',
				'password2': 'StrongPass123!',
			},
			follow=True,
		)
		self.assertEqual(response.status_code, 200)
		new_user = User.objects.filter(username='new_mech').first()
		self.assertIsNotNone(new_user)
		self.assertEqual(new_user.role, 'mechanic')

	def test_manager_dashboard_displays_draft_and_pending_estimates(self):
		from billing.models import Estimate
		cust = Customer.objects.create(full_name='Bob Ross', phone_number='7778888')
		veh = Vehicle.objects.create(customer=cust, registration_number='EST-909', brand='Ford', model_name='Mustang')
		est1 = Estimate.objects.create(customer=cust, vehicle=veh, status='draft', notes='Brake pads replacement')
		est2 = Estimate.objects.create(customer=cust, vehicle=veh, status='pending_approval', notes='Engine tuneup')

		self.client.login(username='mgr1', password='pass')
		res = self.client.get(reverse('accounts:manager_dashboard'))
		self.assertEqual(res.status_code, 200)
		self.assertContains(res, est1.estimate_number)
		self.assertContains(res, est2.estimate_number)

	def test_customer_appointment_estimate_and_job_have_distinct_create_routes(self):
		from appointments.models import Appointment
		from billing.models import Estimate
		from jobcards.models import JobCard
		from services.models import Service

		cust_user = User.objects.create_user(username='carowner', password='pass12345', role='customer')
		cust = Customer.objects.create(full_name='Car Owner', phone_number='9990001', portal_user=cust_user)
		veh = Vehicle.objects.create(customer=cust, registration_number='MY-CAR-1', brand='Toyota', model_name='Prius')
		srv = Service.objects.create(code='SRV-OIL', name='Synthetic Oil Change', standard_price=75.00)

		self.client.login(username='carowner', password='pass12345')

		# 1. Test customer appointments list & booking form
		res_apt_list = self.client.get(reverse('accounts:customer_appointments'))
		self.assertEqual(res_apt_list.status_code, 200)
		self.assertContains(res_apt_list, reverse('accounts:customer_book_appointment'))

		res_apt_form = self.client.get(reverse('accounts:customer_book_appointment'))
		self.assertEqual(res_apt_form.status_code, 200)
		self.assertTemplateUsed(res_apt_form, 'accounts/customer_appointment_form.html')

		res_apt_post = self.client.post(
			reverse('accounts:customer_book_appointment'),
			{
				'vehicle': veh.pk,
				'appointment_date': '2026-09-01',
				'appointment_time': '09:00:00',
				'service_reason': 'Regular Maintenance & Oil Change',
				'notes': 'Checking routine fluid levels',
			},
			follow=True,
		)
		self.assertEqual(res_apt_post.status_code, 200)
		self.assertTrue(Appointment.objects.filter(customer=cust, vehicle=veh).exists())

		# 2. Test customer estimates list & request estimate form
		res_est_list = self.client.get(reverse('accounts:customer_estimates'))
		self.assertEqual(res_est_list.status_code, 200)
		self.assertContains(res_est_list, reverse('accounts:customer_request_estimate'))

		res_est_form = self.client.get(reverse('accounts:customer_request_estimate'))
		self.assertEqual(res_est_form.status_code, 200)
		self.assertTemplateUsed(res_est_form, 'accounts/customer_estimate_form.html')

		res_est_post = self.client.post(
			reverse('accounts:customer_request_estimate'),
			{
				'vehicle': veh.pk,
				'services': [srv.pk],
				'customer_notes': 'Please provide quote for synthetic oil change and filter replacement.',
				'preferred_timeline': 'Next weekend',
			},
			follow=True,
		)
		self.assertEqual(res_est_post.status_code, 200)
		est = Estimate.objects.filter(customer=cust, vehicle=veh).first()
		self.assertIsNotNone(est)
		self.assertIn(srv, est.services.all())
		self.assertGreaterEqual(est.total, 75.00)

		# 3. Test customer repair jobs list & repair request form
		res_job_list = self.client.get(reverse('accounts:customer_jobs'))
		self.assertEqual(res_job_list.status_code, 200)
		self.assertContains(res_job_list, reverse('accounts:customer_request_job'))

		res_job_form = self.client.get(reverse('accounts:customer_request_job'))
		self.assertEqual(res_job_form.status_code, 200)
		self.assertTemplateUsed(res_job_form, 'accounts/customer_job_form.html')

		res_job_post = self.client.post(
			reverse('accounts:customer_request_job'),
			{
				'vehicle': veh.pk,
				'issue_category': 'Engine & Powertrain',
				'complaint': 'Engine makes clicking sound at idle when cold',
				'symptoms': ['Unusual Noise (Squeal, Knock, Grind)'],
				'drivable_status': 'drivable',
				'preferred_dropoff_date': '2026-09-05',
			},
			follow=True,
		)
		self.assertEqual(res_job_post.status_code, 200)
		job = JobCard.objects.filter(customer=cust, vehicle=veh).first()
		self.assertIsNotNone(job)
		self.assertEqual(job.status, JobCard.STATUS_PENDING)
		self.assertIn('Engine makes clicking sound', job.complaint)






class RecruiterLandingPageTests(TestCase):
    def test_homepage_explains_project_and_exposes_all_demo_roles(self):
        response = self.client.get(reverse('accounts:home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Run a workshop from one system.')
        self.assertContains(response, 'name="description"')

        for role in ['manager', 'admin', 'receptionist', 'mechanic', 'customer']:
            self.assertContains(
                response,
                reverse('accounts:demo_login_role', args=[role]),
            )

    def test_homepage_links_to_live_source_repository(self):
        response = self.client.get(reverse('accounts:home'))

        self.assertContains(
            response,
            'https://github.com/chisty23/Car-Workshop-Management-System',
        )
