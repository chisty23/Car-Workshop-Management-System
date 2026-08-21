from django.test import TestCase

from .models import Part, StockMovement


class InventoryModelTests(TestCase):
	def test_stock_movement_updates_part_quantity(self):
		part = Part.objects.create(part_number='P-001', name='Brake Pad', quantity_on_hand=10, reorder_level=2, unit_cost=25)
		StockMovement.objects.create(part=part, movement_type='out', quantity=3)
		part.refresh_from_db()
		self.assertEqual(part.quantity_on_hand, 7)
