from django import forms

from .models import Part, StockMovement


class PartForm(forms.ModelForm):
    class Meta:
        model = Part
        fields = ['part_number', 'name', 'description', 'quantity_on_hand', 'reorder_level', 'unit_cost', 'is_active']


class StockMovementForm(forms.ModelForm):
    class Meta:
        model = StockMovement
        fields = ['part', 'movement_type', 'quantity', 'reference', 'notes']