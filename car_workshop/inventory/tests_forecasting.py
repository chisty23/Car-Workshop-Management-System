from django.test import TestCase

from inventory.forecasting import get_inventory_forecast
from inventory.models import Part, StockMovement


class InventoryForecastingTests(TestCase):
    def setUp(self):
        self.part = Part.objects.create(
            part_number='P-TEST-1',
            name='Test Brake Pad',
            quantity_on_hand=3,
            reorder_level=5,
            unit_cost=30.00,
        )

    def test_inventory_forecast_calculates_critical_stockout(self):
        forecasts = get_inventory_forecast()
        self.assertTrue(len(forecasts) >= 1)
        part_f = next(f for f in forecasts if f['part'].id == self.part.id)
        self.assertEqual(part_f['risk_level'], 'critical')
        self.assertTrue(part_f['recommended_reorder_qty'] > 0)
