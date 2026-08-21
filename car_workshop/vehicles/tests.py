from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from customers.models import Customer
from vehicles.models import Vehicle

User = get_user_model()


class VehicleHistoryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='admin_user', password='password123', role='admin')
        self.customer = Customer.objects.create(full_name='John Doe', phone_number='1234567890')
        self.vehicle = Vehicle.objects.create(customer=self.customer, registration_number='ABC-123', brand='Toyota', model_name='Corolla')

    def test_vehicle_history_view_status_code(self):
        self.client.login(username='admin_user', password='password123')
        response = self.client.get(reverse('vehicles:history', args=[self.vehicle.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ABC-123')
        self.assertContains(response, 'Toyota Corolla')
