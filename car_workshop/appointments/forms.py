from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from vehicles.models import Vehicle
from .models import Appointment


User = get_user_model()


class AppointmentForm(forms.ModelForm):
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    appointment_time = forms.TimeField(
        widget=forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'})
    )

    class Meta:
        model = Appointment
        fields = [
            'customer',
            'vehicle',
            'appointment_date',
            'appointment_time',
            'reason',
            'assigned_mechanic',
            'status',
            'notes',
        ]
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select', 'id': 'id_customer'}),
            'vehicle': forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
            'assigned_mechanic': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe reason for visit or requested services...'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Optional internal notes...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assigned_mechanic'].queryset = User.objects.filter(role='mechanic').order_by('username')
        self.fields['assigned_mechanic'].required = False
        self.fields['assigned_mechanic'].empty_label = 'Select Mechanic (Optional)'
        self.fields['customer'].empty_label = 'Select Customer'
        self.fields['vehicle'].empty_label = 'Select Vehicle'

        if not self.instance.pk and not self.initial.get('appointment_date'):
            self.initial['appointment_date'] = timezone.localdate()

        if 'customer' in self.data:
            try:
                customer_id = int(self.data.get('customer'))
                self.fields['vehicle'].queryset = Vehicle.objects.filter(customer_id=customer_id).order_by('registration_number')
            except (ValueError, TypeError):
                self.fields['vehicle'].queryset = Vehicle.objects.none()
        elif self.instance and self.instance.pk and self.instance.customer_id:
            self.fields['vehicle'].queryset = Vehicle.objects.filter(customer_id=self.instance.customer_id).order_by('registration_number')
        else:
            self.fields['vehicle'].queryset = Vehicle.objects.all().order_by('registration_number')

    def clean(self):
        cleaned_data = super().clean()
        customer = cleaned_data.get('customer')
        vehicle = cleaned_data.get('vehicle')
        if customer and vehicle and vehicle.customer_id != customer.id:
            self.add_error('vehicle', f"Vehicle '{vehicle.registration_number}' does not belong to {customer.full_name}.")
        return cleaned_data
