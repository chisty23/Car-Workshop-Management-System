from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.decorators import role_required
from billing.models import Invoice
from jobcards.models import JobCard

from .forms import VehicleForm
from .models import Vehicle


def _vehicle_rows(vehicles):
	return [
		{
			'cells': [vehicle.registration_number, f'{vehicle.brand} {vehicle.model_name}', vehicle.customer.full_name, vehicle.manufacture_year or '-'],
			'edit_url': reverse('vehicles:edit', args=[vehicle.pk]),
			'delete_url': reverse('vehicles:delete', args=[vehicle.pk]),
			'print_url': reverse('vehicles:history', args=[vehicle.pk]),
		}
		for vehicle in vehicles
	]


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def vehicle_list(request):
	vehicles = Vehicle.objects.select_related('customer').order_by('-created_at')
	return render(request, 'common/module_list.html', {'page_title': 'Vehicles', 'headers': ['Reg. No', 'Vehicle', 'Customer', 'Year'], 'rows': _vehicle_rows(vehicles), 'items': vehicles, 'create_url': reverse('vehicles:create'), 'actions': True})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def vehicle_create(request):
	initial = {}
	if request.GET.get('customer'):
		initial['customer'] = request.GET.get('customer')
	form = VehicleForm(request.POST or None, initial=initial)
	if request.method == 'POST' and form.is_valid():
		vehicle = form.save()
		messages.success(request, f'Vehicle {vehicle.registration_number} added successfully.')
		return redirect('vehicles:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Create vehicle', 'form': form, 'cancel_url': reverse('vehicles:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def vehicle_edit(request, pk):
	vehicle = get_object_or_404(Vehicle, pk=pk)
	form = VehicleForm(request.POST or None, instance=vehicle)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('vehicles:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Edit vehicle', 'form': form, 'cancel_url': reverse('vehicles:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def vehicle_delete(request, pk):
	vehicle = get_object_or_404(Vehicle, pk=pk)
	if request.method == 'POST':
		vehicle.delete()
		return redirect('vehicles:dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': 'vehicle', 'cancel_url': reverse('vehicles:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist', 'customer', 'mechanic'])
def vehicle_history(request, pk):
	vehicle = get_object_or_404(Vehicle.objects.select_related('customer'), pk=pk)

	if request.user.role == 'customer' and getattr(vehicle.customer, 'portal_user_id', None) != request.user.id:
		return redirect('accounts:customer_dashboard')

	jobcards = JobCard.objects.filter(vehicle=vehicle).select_related('assigned_mechanic').prefetch_related('services').order_by('-created_at')
	invoices = Invoice.objects.filter(job_card__vehicle=vehicle).order_by('-issued_at')

	total_spent = invoices.filter(status='paid').aggregate(total=Sum('total_amount'))['total'] or 0

	return render(
		request,
		'vehicles/vehicle_history.html',
		{
			'vehicle': vehicle,
			'customer': vehicle.customer,
			'jobcards': jobcards,
			'invoices': invoices,
			'total_spent': total_spent,
		},
	)
