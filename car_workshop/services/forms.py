from django import forms

from .models import Service


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['code', 'name', 'description', 'standard_price', 'is_active']