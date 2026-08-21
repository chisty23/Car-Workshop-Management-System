from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


def _apply_control_class(field):
    classes = field.widget.attrs.get('class', '')
    field.widget.attrs['class'] = f'{classes} form-control'.strip()


class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Public registration is for customers only.
        # Staff accounts are created by administrators.
        self.fields['role'].initial = 'customer'
        self.fields['role'].disabled = True  # prevent tampering via POST
        self.fields['role'].help_text = 'Public accounts are registered as Customer. Contact an administrator to request a different role.'
        self.fields['email'].required = True
        for field in self.fields.values():
            _apply_control_class(field)
        self.fields['role'].widget.attrs['class'] = 'form-select'

    def clean_role(self):
        # Enforce customer role regardless of submitted data.
        return 'customer'


class StaffUserCreationForm(UserCreationForm):
    ROLE_CHOICES = (
        ('manager', 'Workshop Manager'),
        ('receptionist', 'Service Receptionist'),
        ('mechanic', 'Technician / Mechanic'),
        ('admin', 'System Administrator'),
    )

    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        initial='mechanic',
        widget=forms.Select(attrs={'class': 'form-select'}),
        help_text='Select the operational role and permissions for this staff account.'
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        for name, field in self.fields.items():
            if name != 'role':
                _apply_control_class(field)



class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            _apply_control_class(field)


class ExpressIntakeForm(forms.Form):
    customer_name = forms.CharField(max_length=150, label='Customer Full Name')
    customer_phone = forms.CharField(max_length=30, label='Phone Number')
    customer_email = forms.EmailField(required=False, label='Email (Optional)')

    registration_number = forms.CharField(max_length=30, label='Vehicle Reg Number')
    brand = forms.CharField(max_length=100, label='Make / Brand (e.g. Toyota)')
    model_name = forms.CharField(max_length=100, label='Model Name (e.g. Camry)')
    manufacture_year = forms.IntegerField(required=False, label='Year (Optional)')

    complaint = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), label='Customer Complaint / Work Requested')
    assigned_mechanic = forms.ModelChoiceField(queryset=User.objects.none(), required=False, label='Assign Mechanic (Optional)')
    bay_number = forms.ChoiceField(choices=[
        ('unassigned', 'Unassigned'),
        ('bay_1', 'Bay 1 - General Repair'),
        ('bay_2', 'Bay 2 - Fast Service'),
        ('bay_3', 'Bay 3 - Electrical'),
        ('lift_a', 'Lift A - Alignment & Suspension'),
        ('lift_b', 'Lift B - Heavy Repair'),
        ('wash_bay', 'Wash & Detail Bay'),
    ], initial='bay_1', label='Service Bay')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assigned_mechanic'].queryset = User.objects.filter(role='mechanic')
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                _apply_control_class(field)


class UserRoleAssignForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['role', 'is_active']
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select'}),
        }


class CustomerVehicleRegistrationForm(forms.ModelForm):
    """Self-service vehicle registration for customers in their Virtual Garage."""
    class Meta:
        from vehicles.models import Vehicle
        model = Vehicle
        fields = [
            'registration_number',
            'brand',
            'model_name',
            'manufacture_year',
            'fuel_type',
            'color',
            'engine_number',
            'chassis_number',
            'notes',
        ]
        widgets = {
            'registration_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. DHK-METRO-GA-11-2233'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Toyota, Honda, BMW'}),
            'model_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Corolla, Civic, Axio'}),
            'manufacture_year': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2022'}),
            'fuel_type': forms.Select(attrs={'class': 'form-select'}),
            'color': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Pearl White, Metallic Silver'}),
            'engine_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Engine Number (Optional)'}),
            'chassis_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Chassis / VIN Number (Optional)'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Any specific features, trim level or vehicle notes (Optional)'}),
        }


class CustomerAppointmentBookingForm(forms.Form):
    """Customer self-service service booking form."""
    TIME_SLOTS = (
        ('09:00:00', '09:00 AM - Morning Slot'),
        ('11:00:00', '11:00 AM - Late Morning Slot'),
        ('14:00:00', '02:00 PM - Afternoon Slot'),
        ('16:00:00', '04:00 PM - Evening Slot'),
    )

    SERVICE_REASONS = (
        ('Regular Maintenance & Oil Change', 'Regular Maintenance & Oil Change'),
        ('Periodic Comprehensive Inspection', 'Periodic 13-Point Comprehensive Inspection'),
        ('Engine & Transmission Diagnostic', 'Engine & Transmission Diagnostic'),
        ('Brake System & Suspension Check', 'Brake System & Suspension Check'),
        ('AC & Climate Control Service', 'AC & Climate Control Service'),
        ('Electrical & Battery Diagnostic', 'Electrical & Battery Diagnostic'),
        ('Tire Alignment & Rotation', 'Tire Alignment & Rotation'),
        ('General Repair / Unusual Noise or Warning Light', 'General Repair / Warning Light Issue'),
    )

    vehicle = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
        label='Select Your Vehicle',
    )
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'id': 'id_appointment_date'}),
        label='Preferred Date',
    )
    appointment_time = forms.ChoiceField(
        choices=TIME_SLOTS,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Preferred Time Slot',
    )
    service_reason = forms.ChoiceField(
        choices=SERVICE_REASONS,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Primary Service Requested',
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe any specific problems, symptoms, or custom service requests...'}),
        label='Additional Details & Symptoms (Optional)',
    )

    def __init__(self, customer, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from vehicles.models import Vehicle
        self.fields['vehicle'].queryset = Vehicle.objects.filter(customer=customer)


class CustomerEstimateRequestForm(forms.Form):
    """Customer self-service quotation / estimate request form."""
    vehicle = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
        label='Select Your Vehicle',
    )
    services = forms.ModelMultipleChoiceField(
        queryset=None,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        label='Requested Services & Maintenance Packages',
    )
    customer_notes = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Describe required work, issues you are experiencing, part replacements or custom service requests in detail...'
        }),
        label='Scope of Work / Requirements Description',
        required=True,
    )
    preferred_timeline = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. As soon as possible, Next week, Before upcoming trip...'
        }),
        label='Target / Preferred Completion Timeline (Optional)',
    )

    def __init__(self, customer, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from vehicles.models import Vehicle
        from services.models import Service
        self.fields['vehicle'].queryset = Vehicle.objects.filter(customer=customer)
        self.fields['services'].queryset = Service.objects.filter(is_active=True).order_by('name')


class CustomerRepairRequestForm(forms.Form):
    """Customer self-service vehicle repair & service intake request form."""
    CATEGORY_CHOICES = (
        ('Engine & Powertrain', 'Engine & Powertrain (Misfires, Noises, Overheating, Check Engine Light)'),
        ('Brake & Suspension', 'Brake & Suspension (Squeaking, Shaking, Soft Pedal, Struts)'),
        ('Electrical & Battery', 'Electrical & Battery (Starting trouble, Alternator, Wiring, Lights)'),
        ('AC & Climate Control', 'AC & Climate Control (Not cooling, Odor, Blower Fan)'),
        ('Transmission & Drivetrain', 'Transmission & Drivetrain (Gear slip, Fluid leak, Hard shift)'),
        ('Exhaust & Emissions', 'Exhaust & Emissions (Loud exhaust, Smoke, Catalytic converter)'),
        ('Body & Collision Repair', 'Body, Glass & Interior Repair (Dents, Bumper, Trim)'),
        ('Routine Comprehensive Service', 'Routine Comprehensive Service & Fluid Flush'),
        ('General Diagnostic / Other', 'General Diagnostic / Unsure of cause'),
    )

    SYMPTOM_CHOICES = (
        ('Warning Light (Check Engine / ABS / Battery)', 'Dashboard Warning Light (Check Engine / ABS / Oil / Battery)'),
        ('Unusual Noise (Squeal, Knock, Grind)', 'Unusual Squealing, Grinding, or Knocking Noise'),
        ('Fluid Leak Under Vehicle', 'Fluid Leak Under Vehicle (Oil / Coolant / Brake Fluid)'),
        ('Smoke or Burning Smell', 'Smoke from Exhaust or Burning Smell in Cabin'),
        ('Vibration or Shaking', 'Vibration or Shaking While Driving or Braking'),
        ('Hard Starting or Dead Battery', 'Engine Hard to Start or Dead Battery'),
        ('Loss of Power or Sluggish Acceleration', 'Loss of Engine Power or Acceleration Delay'),
        ('AC Not Cooling Properly', 'AC Not Blowing Cold Air'),
    )

    DRIVABLE_CHOICES = (
        ('drivable', 'Vehicle is drivable (I will drive it to the workshop)'),
        ('towing_required', 'Vehicle is broken down / not safe to drive (Requires towing assistance)'),
    )

    vehicle = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
        label='Select Your Vehicle',
    )
    issue_category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Primary Issue Category',
    )
    complaint = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Provide full details about the issue: when it happens (cold start, highway speed, braking), symptoms, duration, and any previous repair history...'
        }),
        label='Detailed Problem Description & Complaints',
        required=True,
    )
    symptoms = forms.MultipleChoiceField(
        choices=SYMPTOM_CHOICES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        label='Observable Symptoms (Check all that apply)',
    )
    drivable_status = forms.ChoiceField(
        choices=DRIVABLE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        initial='drivable',
        label='Vehicle Drivability Status',
    )
    preferred_dropoff_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Preferred Drop-off Date (Optional)',
    )

    def __init__(self, customer, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from vehicles.models import Vehicle
        self.fields['vehicle'].queryset = Vehicle.objects.filter(customer=customer)


