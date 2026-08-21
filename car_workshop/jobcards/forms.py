from django import forms
from django.contrib.auth import get_user_model

from vehicles.models import Vehicle

from .models import Inspection, JobCard

User = get_user_model()


class JobCardForm(forms.ModelForm):
    """Full job card form for admin / manager / receptionist."""

    labor_hours = forms.DecimalField(
        required=False,
        initial=0.00,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.25', 'placeholder': '0.00'})
    )
    estimated_cost = forms.DecimalField(
        required=False,
        initial=0.00,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '1.00', 'placeholder': '0.00'})
    )
    estimated_delivery = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    class Meta:
        model = JobCard
        fields = [
            'customer',
            'vehicle',
            'assigned_mechanic',
            'bay_number',
            'labor_hours',
            'services',
            'status',
            'complaint',
            'diagnosis',
            'work_notes',
            'estimated_cost',
            'estimated_delivery',
        ]
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select', 'id': 'id_customer'}),
            'vehicle': forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
            'assigned_mechanic': forms.Select(attrs={'class': 'form-select'}),
            'bay_number': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'services': forms.CheckboxSelectMultiple(),
            'complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe customer complaints or requested service (required)...'}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Initial inspection / diagnostic notes (optional)...'}),
            'work_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Internal work notes / technician remarks (optional)...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only mechanics should appear in the "Assign Mechanic" dropdown.
        self.fields['assigned_mechanic'].queryset = User.objects.filter(
            role='mechanic'
        ).order_by('username')
        self.fields['assigned_mechanic'].required = False

        # Non-strict defaults for optional/pre-filled fields
        self.fields['bay_number'].required = False
        self.fields['status'].required = False
        self.fields['bay_number'].initial = 'unassigned'
        self.fields['status'].initial = JobCard.STATUS_PENDING

        # Filter vehicle choices if customer is supplied
        customer_id = None
        if self.data and self.data.get('customer'):
            try:
                customer_id = int(self.data['customer'])
            except (ValueError, TypeError):
                pass
        elif self.instance and self.instance.pk and self.instance.customer_id:
            customer_id = self.instance.customer_id

        if customer_id:
            self.fields['vehicle'].queryset = Vehicle.objects.filter(
                customer_id=customer_id
            )
        else:
            self.fields['vehicle'].queryset = Vehicle.objects.all()

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('labor_hours') is None:
            cleaned_data['labor_hours'] = 0.00
        if cleaned_data.get('estimated_cost') is None:
            cleaned_data['estimated_cost'] = 0.00
        if not cleaned_data.get('bay_number'):
            cleaned_data['bay_number'] = 'unassigned'
        if not cleaned_data.get('status'):
            cleaned_data['status'] = JobCard.STATUS_PENDING

        customer = cleaned_data.get('customer')
        vehicle = cleaned_data.get('vehicle')
        if customer and vehicle and vehicle.customer_id != customer.pk:
            self.add_error(
                'vehicle',
                f'The vehicle "{vehicle.registration_number}" belongs to {vehicle.customer.full_name}, not {customer.full_name}. Please choose a vehicle registered to this customer.',
            )
        return cleaned_data


class MechanicJobCardUpdateForm(forms.ModelForm):
    """Restricted job card form for mechanics — only work-relevant fields."""

    class Meta:
        model = JobCard
        fields = [
            'diagnosis',
            'work_notes',
            'labor_hours',
        ]
        widgets = {
            'diagnosis': forms.Textarea(attrs={'rows': 4}),
            'work_notes': forms.Textarea(attrs={'rows': 4}),
        }


class JobCardStatusUpdateForm(forms.Form):
    status = forms.ChoiceField(choices=JobCard.STATUS_CHOICES)
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 4}))


class InspectionForm(forms.ModelForm):
    class Meta:
        model = Inspection
        fields = [
            'inspection_date',
            'odometer',
            'general_summary',
            'mechanic_notes',
            'inspection_photo',
            'engine_oil',
            'coolant',
            'brake_fluid',
            'battery',
            'brakes',
            'tires',
            'lights',
            'suspension',
            'steering',
            'air_filter',
            'transmission',
            'exterior',
            'interior',
        ]