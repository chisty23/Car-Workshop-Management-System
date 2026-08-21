from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.decorators import role_required
from jobcards.models import JobCard

from .forms import AppointmentForm
from .models import Appointment


ALLOWED_ROLES = ['admin', 'manager', 'receptionist', 'mechanic']
MANAGE_ROLES = ['admin', 'manager', 'receptionist']


def _status_counts(queryset):
    return {
        'scheduled': queryset.filter(status=Appointment.STATUS_SCHEDULED).count(),
        'confirmed': queryset.filter(status=Appointment.STATUS_CONFIRMED).count(),
        'checked_in': queryset.filter(status=Appointment.STATUS_CHECKED_IN).count(),
        'completed': queryset.filter(status=Appointment.STATUS_COMPLETED).count(),
    }


@login_required
@role_required(ALLOWED_ROLES)
def appointment_list(request):
    queryset = Appointment.objects.select_related('customer', 'vehicle', 'assigned_mechanic').all()

    if request.user.role == 'mechanic':
        queryset = queryset.filter(assigned_mechanic=request.user)

    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    mechanic = request.GET.get('mechanic', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()
    scope = request.GET.get('scope', '').strip()

    if query:
        queryset = queryset.filter(
            Q(appointment_number__icontains=query)
            | Q(customer__full_name__icontains=query)
            | Q(vehicle__registration_number__icontains=query)
            | Q(reason__icontains=query)
        )

    if status:
        queryset = queryset.filter(status=status)

    if mechanic and request.user.role != 'mechanic':
        queryset = queryset.filter(assigned_mechanic_id=mechanic)

    if date_from:
        queryset = queryset.filter(appointment_date__gte=date_from)

    if date_to:
        queryset = queryset.filter(appointment_date__lte=date_to)

    today = timezone.localdate()
    if scope == 'today':
        queryset = queryset.filter(appointment_date=today)
    elif scope == 'upcoming':
        queryset = queryset.filter(appointment_date__gte=today).exclude(
            status__in=[Appointment.STATUS_COMPLETED, Appointment.STATUS_CANCELLED, Appointment.STATUS_NO_SHOW]
        )

    appointments = queryset.order_by('appointment_date', 'appointment_time')

    return render(
        request,
        'appointments/appointment_list.html',
        {
            'page_title': 'Appointments',
            'appointments': appointments,
            'status_counts': _status_counts(queryset),
            'create_url': reverse('appointments:create') if request.user.role in MANAGE_ROLES else '',
            'can_manage': request.user.role in MANAGE_ROLES,
        },
    )


@login_required
@role_required(ALLOWED_ROLES)
def today_appointments(request):
    params = request.GET.copy()
    params['scope'] = 'today'
    return redirect(f"{reverse('appointments:dashboard')}?{params.urlencode()}")


@login_required
@role_required(ALLOWED_ROLES)
def upcoming_appointments(request):
    params = request.GET.copy()
    params['scope'] = 'upcoming'
    return redirect(f"{reverse('appointments:dashboard')}?{params.urlencode()}")


@login_required
@role_required(MANAGE_ROLES)
def appointment_create(request):
    form = AppointmentForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.created_by = request.user
            appointment.save()
            messages.success(request, f'Appointment {appointment.appointment_number} scheduled successfully!')
            return redirect('appointments:dashboard')
        else:
            messages.error(request, 'Please correct the errors in the form before saving.')
    return render(
        request,
        'appointments/appointment_form.html',
        {
            'page_title': 'Schedule New Appointment',
            'form': form,
            'cancel_url': reverse('appointments:dashboard'),
            'vehicles_url': reverse('jobcards:vehicles_by_customer'),
            'create_customer_url': reverse('customers:create'),
            'create_vehicle_url': reverse('vehicles:create'),
        },
    )


@login_required
@role_required(MANAGE_ROLES)
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    form = AppointmentForm(request.POST or None, instance=appointment)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, f'Appointment {appointment.appointment_number} updated successfully!')
            return redirect('appointments:dashboard')
        else:
            messages.error(request, 'Please correct the errors in the form before saving.')
    return render(
        request,
        'appointments/appointment_form.html',
        {
            'page_title': f'Edit Appointment ({appointment.appointment_number})',
            'form': form,
            'cancel_url': reverse('appointments:dashboard'),
            'vehicles_url': reverse('jobcards:vehicles_by_customer'),
            'create_customer_url': reverse('customers:create'),
            'create_vehicle_url': reverse('vehicles:create'),
        },
    )


@login_required
@role_required(MANAGE_ROLES)
def appointment_cancel(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.status = Appointment.STATUS_CANCELLED
        appointment.save(update_fields=['status', 'updated_at'])
        return redirect('appointments:dashboard')
    return render(request, 'common/module_confirm_delete.html', {'page_title': 'appointment (cancel)', 'cancel_url': reverse('appointments:dashboard')})


@login_required
@role_required(MANAGE_ROLES)
def appointment_check_in(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)

    open_job = (
        JobCard.objects.filter(customer=appointment.customer, vehicle=appointment.vehicle)
        .exclude(status__in=[JobCard.STATUS_DELIVERED, JobCard.STATUS_CANCELLED])
        .order_by('-created_at')
        .first()
    )

    if open_job is None:
        open_job = JobCard.objects.create(
            customer=appointment.customer,
            vehicle=appointment.vehicle,
            assigned_mechanic=appointment.assigned_mechanic,
            created_by=request.user,
            complaint=appointment.reason,
        )
    elif appointment.assigned_mechanic_id and open_job.assigned_mechanic_id is None:
        open_job.assigned_mechanic = appointment.assigned_mechanic
        open_job.save(update_fields=['assigned_mechanic', 'updated_at'])

    appointment.status = Appointment.STATUS_CHECKED_IN
    appointment.save(update_fields=['status', 'updated_at'])

    return redirect('jobcards:edit', pk=open_job.pk)
