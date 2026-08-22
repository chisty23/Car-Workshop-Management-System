from django.test import TestCase, override_settings
from unittest.mock import patch, MagicMock


from customers.models import Customer
from vehicles.models import Vehicle
from jobcards.models import JobCard
from billing.models import Estimate
from car_workshop.firebase_sync import (
    serialize_customer,
    serialize_vehicle,
    serialize_jobcard,
    serialize_estimate,
    sync_document,
)


class FirebaseSyncTestCase(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            full_name="Jane Doe",
            phone_number="01700000000",
            email="jane@example.com",
            address="123 Main St",
        )
        self.vehicle = Vehicle.objects.create(
            customer=self.customer,
            registration_number="DHK-1234",
            brand="Toyota",
            model_name="Corolla",
            manufacture_year=2021,
        )
        self.jobcard = JobCard.objects.create(
            customer=self.customer,
            vehicle=self.vehicle,
            complaint="Brake check",
            labor_hours=1.5,
            estimated_cost=100.0,
        )

    def test_serialization(self):
        cust_data = serialize_customer(self.customer)
        self.assertEqual(cust_data['full_name'], "Jane Doe")
        self.assertEqual(cust_data['phone_number'], "01700000000")

        veh_data = serialize_vehicle(self.vehicle)
        self.assertEqual(veh_data['registration_number'], "DHK-1234")
        self.assertEqual(veh_data['customer_name'], "Jane Doe")

        jc_data = serialize_jobcard(self.jobcard)
        self.assertEqual(jc_data['complaint'], "Brake check")
        self.assertEqual(jc_data['vehicle_reg'], "DHK-1234")

    @override_settings(FIREBASE_AUTO_SYNC=True)
    @patch('car_workshop.firebase_sync.get_firestore_client')
    def test_sync_document_mocked(self, mock_get_client):

        mock_db = MagicMock()
        mock_get_client.return_value = mock_db

        mock_doc = MagicMock()
        mock_db.collection.return_value.document.return_value = mock_doc

        # Test sync
        sync_document(self.customer, delete=False)
        mock_db.collection.assert_called_with('customers')
        mock_doc.set.assert_called_once()

        # Test delete sync
        sync_document(self.customer, delete=True)
        mock_doc.delete.assert_called_once()
