from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from customers.models import Customer
from vehicles.models import Vehicle


class DemoModeTests(TestCase):
    def _demo_login(self, role):
        return self.client.post(
            reverse('accounts:demo_login_role', args=[role]), follow=True
        )

    def test_demo_login_creates_demo_user_and_shows_banner(self):
        response = self._demo_login('manager')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='demo').exists())
        self.assertContains(response, 'Demo mode')

    def test_demo_writes_are_rolled_back(self):
        self._demo_login('customer')

        vehicles_before = Vehicle.objects.count()
        customers_before = Customer.objects.count()

        response = self.client.post(
            reverse('accounts:customer_vehicle_add'),
            {
                'registration_number': 'DEMO-SMOKE-9999',
                'brand': 'Toyota',
                'model_name': 'Corolla',
                'manufacture_year': 2020,
                'fuel_type': 'petrol',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        # Both the auto-created Customer profile and the Vehicle are rolled back.
        self.assertEqual(Vehicle.objects.count(), vehicles_before)
        self.assertEqual(Customer.objects.count(), customers_before)

    def test_demo_role_is_impersonated_in_memory(self):
        self._demo_login('admin')
        # Follow the dashboard redirect to the admin dashboard.
        response = self.client.get(reverse('accounts:dashboard_redirect'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('accounts:admin_dashboard'))
