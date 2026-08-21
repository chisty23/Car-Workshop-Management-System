from django import forms

from .models import Vehicle


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['customer', 'registration_number', 'brand', 'model_name', 'manufacture_year', 'engine_number', 'chassis_number', 'color', 'fuel_type', 'notes']