from datetime import date, time

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from customers.models import Customer
from jobcards.models import JobCard
from vehicles.models import Vehicle

from .models import Appointment


User = get_user_model()


class AppointmentTests(TestCase):
    def setUp(self):
        self.receptionist = User.objects.create_user(username='recept', password='pass12345', role='receptionist')
        self.mechanic = User.objects.create_user(username='mech', password='pass12345', role='mechanic')
        self.customer = Customer.objects.create(full_name='John Doe', phone_number='5551111')
        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            registration_number='DHA-1001',
            brand='Toyota',
            model_name='Axio',
        )

    def test_creation_and_status(self):
        appointment = Appointment.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            appointment_date=date.today(),
            appointment_time=time(10, 30),
            reason='Engine check',
            assigned_mechanic=self.mechanic,
            created_by=self.receptionist,
        )
        self.assertEqual(appointment.status, Appointment.STATUS_SCHEDULED)
        self.assertTrue(appointment.appointment_number.startswith('APT-'))

    def test_permissions_for_mechanic_create_denied(self):
        self.client.login(username='mech', password='pass12345')
        response = self.client.get(reverse('appointments:create'))
        self.assertEqual(response.status_code, 403)

    def test_customer_vehicle_relationship_validation(self):
        other_customer = Customer.objects.create(full_name='Jane Roe', phone_number='5552222')
        appointment = Appointment(
            customer=other_customer,
            vehicle=self.vehicle,
            appointment_date=date.today(),
            appointment_time=time(11, 0),
            reason='Brake issue',
        )
        with self.assertRaises(ValidationError):
            appointment.full_clean()

    def test_check_in_creates_jobcard_and_updates_status(self):
        appointment = Appointment.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            appointment_date=date.today(),
            appointment_time=time(9, 0),
            reason='AC not cooling',
            created_by=self.receptionist,
        )
        self.client.login(username='recept', password='pass12345')
        response = self.client.get(reverse('appointments:check_in', args=[appointment.pk]))
        self.assertEqual(response.status_code, 302)

        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.STATUS_CHECKED_IN)
        self.assertTrue(JobCard.objects.filter(customer=self.customer, vehicle=self.vehicle, complaint='AC not cooling').exists())

    def test_appointment_create_post_success(self):
        self.client.login(username='recept', password='pass12345')
        post_data = {
            'customer': self.customer.pk,
            'vehicle': self.vehicle.pk,
            'appointment_date': '2026-08-25',
            'appointment_time': '14:30',
            'reason': 'Full engine diagnostic',
            'assigned_mechanic': self.mechanic.pk,
            'status': 'scheduled',
            'notes': 'Customer requested morning pickup',
        }
        response = self.client.post(reverse('appointments:create'), data=post_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('appointments:dashboard'))

        created = Appointment.objects.filter(customer=self.customer, reason='Full engine diagnostic').first()
        self.assertIsNotNone(created)
        self.assertEqual(created.created_by, self.receptionist)
        self.assertEqual(created.assigned_mechanic, self.mechanic)

    def test_appointment_create_post_mismatched_vehicle_fails(self):
        other_customer = Customer.objects.create(full_name='Alice Smith', phone_number='5553333')
        self.client.login(username='recept', password='pass12345')
        post_data = {
            'customer': other_customer.pk,
            'vehicle': self.vehicle.pk,  # vehicle belongs to self.customer, not other_customer
            'appointment_date': '2026-08-25',
            'appointment_time': '14:30',
            'reason': 'Oil change',
            'status': 'scheduled',
        }
        response = self.client.post(reverse('appointments:create'), data=post_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Appointment.objects.filter(customer=other_customer).exists())

