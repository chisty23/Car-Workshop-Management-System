from django import forms

from jobcards.models import JobCard
from .models import Estimate, Invoice


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['job_card', 'status', 'tax_amount', 'notes']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Exclude cancelled job cards and those that already have an invoice,
        # unless we're editing an existing invoice (in which case keep its own job_card).
        existing_invoiced_ids = Invoice.objects.values_list('job_card_id', flat=True)
        qs = JobCard.objects.exclude(status='cancelled')
        if self.instance and self.instance.pk:
            # Allow the current job_card to remain selectable when editing.
            qs = qs.filter(
                pk__in=list(qs.exclude(pk__in=existing_invoiced_ids).values_list('pk', flat=True))
                + [self.instance.job_card_id]
            )
        else:
            # New invoice: exclude job cards that already have invoices.
            qs = qs.exclude(pk__in=existing_invoiced_ids)
        self.fields['job_card'].queryset = qs.select_related('customer', 'vehicle').order_by('-created_at')


from vehicles.models import Vehicle


class EstimateForm(forms.ModelForm):
    parts_amount = forms.DecimalField(
        required=False,
        initial=0.00,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00', 'id': 'id_parts_amount'})
    )
    labor_amount = forms.DecimalField(
        required=False,
        initial=0.00,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00', 'id': 'id_labor_amount'})
    )
    discount_amount = forms.DecimalField(
        required=False,
        initial=0.00,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00', 'id': 'id_discount_amount'})
    )
    tax_amount = forms.DecimalField(
        required=False,
        initial=0.00,
        min_value=0,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00', 'id': 'id_tax_amount'})
    )
    validity_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

    class Meta:
        model = Estimate
        fields = [
            'customer',
            'vehicle',
            'job_card',
            'services',
            'parts_amount',
            'labor_amount',
            'discount_amount',
            'tax_amount',
            'notes',
            'validity_date',
            'status',
        ]
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select', 'id': 'id_customer'}),
            'vehicle': forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
            'job_card': forms.Select(attrs={'class': 'form-select', 'id': 'id_job_card'}),
            'services': forms.CheckboxSelectMultiple(),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Estimate notes or terms (optional)...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].required = False
        self.fields['status'].initial = Estimate.STATUS_DRAFT

        # Exclude cancelled/delivered job cards from the estimate's job_card dropdown.
        job_card_qs = (
            JobCard.objects
            .exclude(status__in=['cancelled', 'delivered'])
            .select_related('customer', 'vehicle')
            .order_by('-created_at')
        )

        customer_id = None
        if self.data and self.data.get('customer'):
            try:
                customer_id = int(self.data['customer'])
            except (ValueError, TypeError):
                pass
        elif self.instance and self.instance.pk and self.instance.customer_id:
            customer_id = self.instance.customer_id

        if customer_id:
            self.fields['vehicle'].queryset = Vehicle.objects.filter(customer_id=customer_id)
            self.fields['job_card'].queryset = job_card_qs.filter(customer_id=customer_id)
        else:
            self.fields['vehicle'].queryset = Vehicle.objects.all()
            self.fields['job_card'].queryset = job_card_qs

        self.fields['job_card'].required = False

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('parts_amount') is None:
            cleaned_data['parts_amount'] = 0.00
        if cleaned_data.get('labor_amount') is None:
            cleaned_data['labor_amount'] = 0.00
        if cleaned_data.get('discount_amount') is None:
            cleaned_data['discount_amount'] = 0.00
        if cleaned_data.get('tax_amount') is None:
            cleaned_data['tax_amount'] = 0.00
        if not cleaned_data.get('status'):
            cleaned_data['status'] = Estimate.STATUS_DRAFT

        customer = cleaned_data.get('customer')
        vehicle = cleaned_data.get('vehicle')
        job_card = cleaned_data.get('job_card')

        if customer and vehicle and vehicle.customer_id != customer.pk:
            self.add_error(
                'vehicle',
                f'The vehicle "{vehicle.registration_number}" belongs to {vehicle.customer.full_name}, not {customer.full_name}. Please choose a matching vehicle.',
            )

        if customer and job_card and job_card.customer_id != customer.pk:
            self.add_error(
                'job_card',
                f'Job Card "{job_card.job_number}" belongs to {job_card.customer.full_name}, not {customer.full_name}.',
            )

        return cleaned_data


class RecordPaymentForm(forms.Form):
    payment_amount = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0.01)
    payment_method = forms.ChoiceField(choices=Invoice.PAYMENT_METHOD_CHOICES, initial=Invoice.METHOD_CASH)
    payment_reference = forms.CharField(max_length=100, required=False, help_text="e.g. Transaction ID, Check #")
    notes = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)