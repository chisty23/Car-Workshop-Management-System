from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Count, F, Q, Sum
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone

from appointments.models import Appointment
from billing.models import Estimate, Invoice
from customers.models import Customer
from inventory.models import Part
from jobcards.models import JobCard, JobCardStatusLog
from vehicles.models import Vehicle

from .models import User
from .forms import ExpressIntakeForm, LoginForm, SignupForm, StaffUserCreationForm
from .decorators import role_required
from car_workshop.demo import DEMO_EMAIL, DEMO_ROLES, DEMO_USERNAME
from inventory.forecasting import get_inventory_forecast
from reports.insights import build_dashboard_context, get_upcoming_service_reminders


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    authentication_form = LoginForm

    def get_success_url(self):
        # Redirect to dashboard redirect view
        return reverse_lazy('accounts:dashboard_redirect')

class CustomLogoutView(LogoutView):
    template_name = 'accounts/logged_out.html'
    next_page = reverse_lazy('accounts:login')


def logout_view(request):
    logout(request)
    return redirect('accounts:login')


def home(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    return render(
        request,
        'accounts/home.html',
        {
            'page_title': 'Car Workshop Management System',
            'page_summary': 'A modern workshop operations platform for owners, managers, reception teams, and mechanics.',
        },
    )


def demo_login(request, role='manager'):
    """One-click sandbox login for recruiters.

    Signs the visitor in as a dedicated demo account and marks the session as a
    demo session.  ``DemoModeMiddleware`` then rolls back every database write
    and disables Firestore/chatbot sync, so the recruiter can use every feature
    and read real data without ever changing anything.
    """
    if role not in DEMO_ROLES:
        role = 'manager'

    user, created = User.objects.get_or_create(
        username=DEMO_USERNAME,
        defaults={
            'email': DEMO_EMAIL,
            'first_name': 'Demo',
            'last_name': 'Recruiter',
            'role': 'manager',
            'is_active': True,
            'is_staff': False,
            'is_superuser': False,
        },
    )
    if created:
        user.set_unusable_password()
        user.save(update_fields=['password'])

    login(request, user)
    request.session['demo_mode'] = True
    request.session['demo_role'] = role
    messages.info(
        request,
        f"Demo mode: exploring as {DEMO_ROLES[role]}. "
        "Everything works, but no changes will be saved.",
    )
    return redirect('accounts:dashboard_redirect')


def signup(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        if user.role == 'customer':
            _customer_for_user(user)
        login(request, user)
        return redirect('accounts:dashboard_redirect')

    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def dashboard_redirect(request):
    role = request.user.role
    if role == 'admin':
        return redirect('accounts:admin_dashboard')
    elif role == 'manager':
        return redirect('accounts:manager_dashboard')
    elif role == 'receptionist':
        return redirect('accounts:receptionist_dashboard')
    elif role == 'mechanic':
        return redirect('accounts:mechanic_dashboard')
    elif role == 'customer':
        return redirect('accounts:customer_dashboard')
    else:
        return redirect('accounts:login')


def _render_dashboard(request, role):
    dashboard_context = build_dashboard_context(role)
    return render(
        request,
        'accounts/dashboard.html',
        dashboard_context,
    )


@login_required
@role_required(['admin'])
def admin_dashboard(request):
    dashboard_context = build_dashboard_context('admin')
    users = User.objects.order_by('-date_joined')
    audit_logs = JobCardStatusLog.objects.select_related('job_card', 'changed_by').order_by('-created_at')[:10]
    total_tax = Invoice.objects.aggregate(total=Sum('tax_amount'))['total'] or 0

    context = {
        **dashboard_context,
        'users_list': users,
        'audit_logs': audit_logs,
        'total_tax': total_tax,
        'staff_count': users.exclude(role='customer').count(),
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
@role_required(['admin'])
def staff_create(request):
    form = StaffUserCreationForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Staff account '{user.username}' ({user.get_role_display()}) created successfully.")
            return redirect('accounts:admin_dashboard')
        else:
            messages.error(request, "Please correct the errors in the form before saving.")
    return render(
        request,
        'accounts/staff_create.html',
        {
            'page_title': 'Create Staff User Account',
            'form': form,
            'cancel_url': reverse('accounts:admin_dashboard'),
        },
    )


@login_required
@role_required(['manager'])
def manager_dashboard(request):
    dashboard_context = build_dashboard_context('manager')
    mechanics = User.objects.filter(role='mechanic').annotate(
        active_jobs=Count('assigned_jobcards', filter=Q(assigned_jobcards__status__in=['pending', 'in_progress', 'waiting_parts']))
    )
    low_stock = Part.objects.filter(quantity_on_hand__lte=F('reorder_level'))
    pending_estimates = Estimate.objects.filter(
        status__in=[Estimate.STATUS_DRAFT, Estimate.STATUS_SENT, Estimate.STATUS_PENDING_APPROVAL]
    ).select_related('customer', 'vehicle').order_by('-created_at')
    ai_forecast = get_inventory_forecast()

    context = {
        **dashboard_context,
        'mechanics_workload': mechanics,
        'low_stock_parts': low_stock,
        'pending_estimates': pending_estimates,
        'inventory_forecast': ai_forecast,
    }
    return render(request, 'accounts/manager_dashboard.html', context)


@login_required
@role_required(['receptionist'])
def receptionist_dashboard(request):
    intake_form = ExpressIntakeForm(request.POST or None)
    if request.method == 'POST' and intake_form.is_valid():
        c_name = intake_form.cleaned_data['customer_name']
        c_phone = intake_form.cleaned_data['customer_phone']
        c_email = intake_form.cleaned_data['customer_email']
        customer, _ = Customer.objects.get_or_create(phone_number=c_phone, defaults={'full_name': c_name, 'email': c_email})

        reg = intake_form.cleaned_data['registration_number']
        vehicle, _ = Vehicle.objects.get_or_create(
            registration_number=reg,
            defaults={
                'customer': customer,
                'brand': intake_form.cleaned_data['brand'],
                'model_name': intake_form.cleaned_data['model_name'],
                'manufacture_year': intake_form.cleaned_data['manufacture_year'],
            }
        )

        complaint_txt = intake_form.cleaned_data['complaint']
        from jobcards.ai_estimator import estimate_job_parameters
        ai_est = estimate_job_parameters(complaint_txt)

        jobcard = JobCard.objects.create(
            customer=customer,
            vehicle=vehicle,
            created_by=request.user,
            assigned_mechanic=intake_form.cleaned_data['assigned_mechanic'],
            bay_number=intake_form.cleaned_data['bay_number'],
            complaint=complaint_txt,
            labor_hours=ai_est['suggested_labor_hours'],
            estimated_cost=ai_est['price_range_min'],
            status='pending'
        )
        messages.success(request, f"Express Intake Complete! Created Job Card {jobcard.job_number} for {customer.full_name} ({ai_est['ai_summary']}).")
        return redirect('accounts:receptionist_dashboard')

    today_appointments = Appointment.objects.filter(appointment_date=timezone.localdate()).select_related('customer', 'vehicle').order_by('appointment_time')
    ready_for_pickup = JobCard.objects.filter(status='completed').select_related('customer', 'vehicle')

    context = {
        'intake_form': intake_form,
        'today_appointments': today_appointments,
        'ready_for_pickup': ready_for_pickup,
        'active_jobs_count': JobCard.objects.exclude(status__in=['delivered', 'cancelled']).count(),
    }
    return render(request, 'accounts/receptionist_dashboard.html', context)


@login_required
@role_required(['mechanic'])
def mechanic_dashboard(request):
    assigned_jobs = JobCard.objects.filter(assigned_mechanic=request.user).exclude(status__in=['delivered', 'cancelled']).select_related('customer', 'vehicle').prefetch_related('services')
    completed_today = JobCard.objects.filter(assigned_mechanic=request.user, status='completed').count()
    parts_list = Part.objects.filter(is_active=True).order_by('name')[:15]

    context = {
        'assigned_jobs': assigned_jobs,
        'completed_today': completed_today,
        'parts_list': parts_list,
    }
    return render(request, 'accounts/mechanic_dashboard.html', context)


from .forms import (
    CustomerAppointmentBookingForm,
    CustomerEstimateRequestForm,
    CustomerRepairRequestForm,
    CustomerVehicleRegistrationForm,
    ExpressIntakeForm,
    LoginForm,
    SignupForm,
)


def _customer_for_user(user):
    """Retrieves or links/creates the Customer profile corresponding to a portal User."""
    customer = Customer.objects.filter(portal_user=user).first()
    if customer is not None:
        return customer

    # 1. Try matching by email
    if user.email:
        customer = Customer.objects.filter(email__iexact=user.email, portal_user__isnull=True).first()

    # 2. Try matching by full name or username
    if customer is None:
        customer = Customer.objects.filter(full_name__iexact=user.username, portal_user__isnull=True).first()

    # 3. Try matching by first name + last name
    if customer is None and (user.first_name or user.last_name):
        full_name = f"{user.first_name} {user.last_name}".strip()
        customer = Customer.objects.filter(full_name__iexact=full_name, portal_user__isnull=True).first()

    if customer:
        customer.portal_user = user
        customer.save(update_fields=['portal_user'])
        return customer

    # 4. If no existing walk-in customer matches, create a new Customer profile
    full_name = f"{user.first_name} {user.last_name}".strip() or user.username
    return Customer.objects.create(
        portal_user=user,
        full_name=full_name,
        email=user.email or f"{user.username}@workshop.local",
        phone_number=f"555-{user.id:04d}",
    )


@login_required
@role_required(['customer'])
def customer_dashboard(request):
    customer = _customer_for_user(request.user)
    vehicles = Vehicle.objects.filter(customer=customer)
    upcoming_appointments = Appointment.objects.filter(customer=customer).exclude(
        status__in=[Appointment.STATUS_COMPLETED, Appointment.STATUS_CANCELLED, Appointment.STATUS_NO_SHOW]
    )
    active_jobs = JobCard.objects.filter(customer=customer).exclude(
        status__in=[JobCard.STATUS_DELIVERED, JobCard.STATUS_CANCELLED]
    )
    pending_estimates = Estimate.objects.filter(customer=customer, status__in=['sent', 'pending_approval'])
    all_reminders = get_upcoming_service_reminders()
    my_reminders = [r for r in all_reminders if r['customer'] == customer.full_name]

    return render(
        request,
        'accounts/customer_dashboard.html',
        {
            'customer': customer,
            'vehicles': vehicles,
            'vehicles_count': vehicles.count(),
            'upcoming_appointments_count': upcoming_appointments.count(),
            'active_jobs_count': active_jobs.count(),
            'active_jobs': active_jobs,
            'pending_estimates': pending_estimates,
            'my_reminders': my_reminders,
            'estimate_count': Estimate.objects.filter(customer=customer).count(),
            'invoice_count': Invoice.objects.filter(job_card__customer=customer).count(),
        },
    )


@login_required
@role_required(['customer'])
def customer_vehicles(request):
    customer = _customer_for_user(request.user)
    vehicles = Vehicle.objects.filter(customer=customer).order_by('-created_at')
    return render(
        request,
        'accounts/customer_vehicles.html',
        {
            'customer': customer,
            'vehicles': vehicles,
            'create_vehicle_url': reverse('accounts:customer_vehicle_add'),
        },
    )


@login_required
@role_required(['customer'])
def customer_vehicle_add(request):
    customer = _customer_for_user(request.user)
    form = CustomerVehicleRegistrationForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            vehicle = form.save(commit=False)
            vehicle.customer = customer
            vehicle.save()
            messages.success(request, f"Vehicle {vehicle.registration_number} ({vehicle.brand} {vehicle.model_name}) added to your Virtual Garage!")
            return redirect('accounts:customer_vehicles')
        else:
            messages.error(request, "Please correct the errors in the vehicle registration form.")
    return render(
        request,
        'accounts/customer_vehicle_form.html',
        {
            'page_title': 'Register Vehicle in Virtual Garage',
            'form': form,
            'cancel_url': reverse('accounts:customer_vehicles'),
        },
    )


@login_required
@role_required(['customer'])
def customer_appointments(request):
    customer = _customer_for_user(request.user)
    appointments = Appointment.objects.filter(customer=customer).select_related('vehicle', 'assigned_mechanic').order_by('-appointment_date', '-appointment_time')
    return render(
        request,
        'accounts/customer_appointments.html',
        {
            'customer': customer,
            'appointments': appointments,
            'book_url': reverse('accounts:customer_book_appointment'),
        },
    )


@login_required
@role_required(['customer'])
def customer_book_appointment(request):
    customer = _customer_for_user(request.user)
    # Check if customer has vehicles
    if not customer.vehicles.exists():
        messages.warning(request, "Please register your vehicle in your Virtual Garage first before booking a service.")
        return redirect('accounts:customer_vehicle_add')

    form = CustomerAppointmentBookingForm(customer, request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            vehicle = form.cleaned_data['vehicle']
            appointment_date = form.cleaned_data['appointment_date']
            appointment_time = form.cleaned_data['appointment_time']
            service_reason = form.cleaned_data['service_reason']
            notes = form.cleaned_data['notes']

            apt = Appointment.objects.create(
                customer=customer,
                vehicle=vehicle,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                reason=service_reason,
                notes=notes,
                created_by=request.user,
                status=Appointment.STATUS_SCHEDULED,
            )
            messages.success(request, f"Appointment #{apt.appointment_number} booked successfully! Our workshop reception has received your request.")
            return redirect('accounts:customer_appointments')
        else:
            messages.error(request, "Please correct the errors in the booking form.")

    return render(
        request,
        'accounts/customer_appointment_form.html',
        {
            'page_title': 'Book Workshop Service',
            'form': form,
            'cancel_url': reverse('accounts:customer_appointments'),
            'add_vehicle_url': reverse('accounts:customer_vehicle_add'),
        },
    )


@login_required
@role_required(['customer'])
def customer_appointment_cancel(request, pk):
    customer = _customer_for_user(request.user)
    apt = get_object_or_404(Appointment, pk=pk, customer=customer)
    if request.method == 'POST':
        apt.status = Appointment.STATUS_CANCELLED
        apt.save(update_fields=['status', 'updated_at'])
        messages.info(request, f"Appointment #{apt.appointment_number} has been cancelled.")
    return redirect('accounts:customer_appointments')


@login_required
@role_required(['customer'])
def customer_jobs(request):
    customer = _customer_for_user(request.user)
    jobs = JobCard.objects.filter(customer=customer).select_related('vehicle', 'assigned_mechanic').prefetch_related('services').order_by('-created_at')
    return render(
        request,
        'accounts/customer_jobs.html',
        {
            'customer': customer,
            'jobs': jobs,
            'request_job_url': reverse('accounts:customer_request_job'),
        },
    )


@login_required
@role_required(['customer'])
def customer_request_job(request):
    customer = _customer_for_user(request.user)
    if not customer.vehicles.exists():
        messages.warning(request, "Please register your vehicle in your Virtual Garage first before submitting a repair request.")
        return redirect('accounts:customer_vehicle_add')

    form = CustomerRepairRequestForm(customer, request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            vehicle = form.cleaned_data['vehicle']
            issue_category = form.cleaned_data['issue_category']
            complaint_text = form.cleaned_data['complaint']
            symptoms = form.cleaned_data.get('symptoms', [])
            drivable_status = form.cleaned_data.get('drivable_status')
            preferred_date = form.cleaned_data.get('preferred_dropoff_date')

            symptoms_str = ", ".join(symptoms) if symptoms else "None specified"
            drivable_label = dict(CustomerRepairRequestForm.DRIVABLE_CHOICES).get(drivable_status, drivable_status)
            
            full_complaint = (
                f"[{issue_category}] {complaint_text}\n\n"
                f"• Observable Symptoms: {symptoms_str}\n"
                f"• Vehicle Condition: {drivable_label}"
            )
            if preferred_date:
                full_complaint += f"\n• Target Drop-off Date: {preferred_date}"

            job = JobCard.objects.create(
                customer=customer,
                vehicle=vehicle,
                complaint=full_complaint,
                status=JobCard.STATUS_PENDING,
                created_by=request.user,
            )
            messages.success(request, f"Repair Intake Request #{job.job_number} submitted successfully! Our reception desk will assign a technician bay.")
            return redirect('accounts:customer_jobs')
        else:
            messages.error(request, "Please correct the errors in the repair intake request form.")

    return render(
        request,
        'accounts/customer_job_form.html',
        {
            'page_title': 'Submit Repair & Service Intake Request',
            'form': form,
            'cancel_url': reverse('accounts:customer_jobs'),
            'add_vehicle_url': reverse('accounts:customer_vehicle_add'),
        },
    )


@login_required
@role_required(['customer'])
def customer_estimates(request):
    customer = _customer_for_user(request.user)
    estimates = Estimate.objects.filter(customer=customer).select_related('vehicle', 'job_card').prefetch_related('services').order_by('-created_at')
    return render(
        request,
        'accounts/customer_estimates.html',
        {
            'customer': customer,
            'estimates': estimates,
            'request_estimate_url': reverse('accounts:customer_request_estimate'),
        },
    )


@login_required
@role_required(['customer'])
def customer_request_estimate(request):
    customer = _customer_for_user(request.user)
    if not customer.vehicles.exists():
        messages.warning(request, "Please register your vehicle in your Virtual Garage first before requesting an estimate.")
        return redirect('accounts:customer_vehicle_add')

    form = CustomerEstimateRequestForm(customer, request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            vehicle = form.cleaned_data['vehicle']
            services = form.cleaned_data.get('services')
            customer_notes = form.cleaned_data['customer_notes']
            preferred_timeline = form.cleaned_data.get('preferred_timeline')

            notes_content = f"Customer Quotation Request.\nTarget Timeline: {preferred_timeline or 'Standard'}\nRequested Scope: {customer_notes}"

            est = Estimate.objects.create(
                customer=customer,
                vehicle=vehicle,
                status=Estimate.STATUS_PENDING_APPROVAL,
                notes=notes_content,
                created_by=request.user,
            )
            if services:
                est.services.set(services)
            est.recalculate_totals()
            est.save(update_fields=['subtotal', 'total'])

            messages.success(request, f"Quotation request #{est.estimate_number} submitted successfully! Workshop estimators are preparing your itemized quote.")
            return redirect('accounts:customer_estimates')
        else:
            messages.error(request, "Please correct the errors in the quotation request form.")

    from services.models import Service
    available_services = Service.objects.filter(is_active=True).order_by('name')

    return render(
        request,
        'accounts/customer_estimate_form.html',
        {
            'page_title': 'Request Service Quotation & Estimate',
            'form': form,
            'services': available_services,
            'cancel_url': reverse('accounts:customer_estimates'),
            'add_vehicle_url': reverse('accounts:customer_vehicle_add'),
        },
    )



@login_required
@role_required(['customer'])
def customer_invoices(request):
    customer = _customer_for_user(request.user)
    invoices = Invoice.objects.filter(job_card__customer=customer).select_related('job_card__vehicle').order_by('-issued_at')
    return render(request, 'accounts/customer_invoices.html', {'invoices': invoices})


@login_required
def global_search_api(request):
    q = request.GET.get('q', '').strip()
    if not q or len(q) < 2:
        return JsonResponse({'results': []})

    results = []

    # 1. Customers
    customers = Customer.objects.filter(
        Q(full_name__icontains=q) | Q(phone_number__icontains=q) | Q(email__icontains=q)
    )[:5]
    for item in customers:
        results.append({
            'type': 'Customer',
            'icon': 'bi-person',
            'title': item.full_name,
            'subtitle': f"Phone: {item.phone_number} | Email: {item.email or '-'}",
            'url': reverse('customers:dashboard')
        })

    # 2. Vehicles
    vehicles = Vehicle.objects.filter(
        Q(registration_number__icontains=q) | Q(brand__icontains=q) | Q(model_name__icontains=q) | Q(chassis_number__icontains=q)
    ).select_related('customer')[:5]
    for item in vehicles:
        results.append({
            'type': 'Vehicle',
            'icon': 'bi-car-front',
            'title': f"{item.brand} {item.model_name} ({item.registration_number})",
            'subtitle': f"Owner: {item.customer.full_name} | Reg: {item.registration_number}",
            'url': reverse('vehicles:history', args=[item.pk])
        })

    # 3. Job Cards
    jobcards = JobCard.objects.filter(
        Q(job_number__icontains=q) | Q(complaint__icontains=q) | Q(customer__full_name__icontains=q) | Q(vehicle__registration_number__icontains=q)
    ).select_related('customer', 'vehicle')[:5]
    for item in jobcards:
        results.append({
            'type': 'Job Card',
            'icon': 'bi-clipboard-data',
            'title': f"{item.job_number} - {item.get_status_display()}",
            'subtitle': f"Customer: {item.customer.full_name} | Vehicle: {item.vehicle.registration_number}",
            'url': reverse('jobcards:edit', args=[item.pk])
        })

    # 4. Invoices
    invoices = Invoice.objects.filter(
        Q(invoice_number__icontains=q) | Q(job_card__job_number__icontains=q) | Q(job_card__customer__full_name__icontains=q)
    ).select_related('job_card__customer')[:5]
    for item in invoices:
        results.append({
            'type': 'Invoice',
            'icon': 'bi-receipt',
            'title': f"Invoice {item.invoice_number} - ${item.total_amount:.2f}",
            'subtitle': f"Status: {item.get_status_display()} | Customer: {item.job_card.customer.full_name}",
            'url': reverse('billing:invoice_print', args=[item.pk])
        })

    return JsonResponse({'results': results})