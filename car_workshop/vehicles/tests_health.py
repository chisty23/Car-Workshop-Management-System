from django.test import TestCase

from customers.models import Customer
from vehicles.health_score import calculate_vehicle_health_score
from vehicles.models import Vehicle


class VehicleHealthScorecardTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(full_name='Alice Smith', phone_number='5559876')
        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            registration_number='SCORE-01',
            brand='Toyota',
            model_name='Camry',
            manufacture_year=2015,
        )

    def test_health_score_calculation(self):
        data = calculate_vehicle_health_score(self.vehicle)
        self.assertTrue(0 <= data['score'] <= 100)
        self.assertIn('warnings', data)
        self.assertTrue(len(data['warnings']) > 0)
