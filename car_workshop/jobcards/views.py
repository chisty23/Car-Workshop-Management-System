from django.http import JsonResponse
import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.decorators import role_required
from vehicles.models import Vehicle

from .forms import InspectionForm, JobCardForm, JobCardStatusUpdateForm, MechanicJobCardUpdateForm
from .models import Inspection, JobCard, JobCardStatusLog


def _jobcard_rows(jobcards):
	return [
		{
			'cells': [jobcard.job_number, jobcard.customer.full_name, jobcard.vehicle.registration_number, jobcard.get_status_display(), jobcard.assigned_mechanic.username if jobcard.assigned_mechanic else '-', 'Done' if jobcard.has_inspection else 'Pending'],
			'edit_url': reverse('jobcards:edit', args=[jobcard.pk]),
			'delete_url': reverse('jobcards:delete', args=[jobcard.pk]),
			'print_url': reverse('jobcards:inspection_print', args=[jobcard.pk]) if jobcard.has_inspection else '',
		}
		for jobcard in jobcards
	]


def _inspection_rows(jobcards):
	return [
		{
			'job_number': jobcard.job_number,
			'customer': jobcard.customer.full_name,
			'vehicle': jobcard.vehicle.registration_number,
			'status': jobcard.get_status_display(),
			'inspection_state': 'Completed' if jobcard.has_inspection else 'Pending',
			'inspection_url': reverse('jobcards:inspection', args=[jobcard.pk]),
			'print_url': reverse('jobcards:inspection_print', args=[jobcard.pk]) if jobcard.has_inspection else '',
		}
		for jobcard in jobcards
	]


@login_required
@role_required(['admin', 'manager', 'receptionist', 'mechanic'])
def jobcard_list(request):
	jobcards = JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic')
	if request.user.role == 'mechanic':
		jobcards = jobcards.filter(assigned_mechanic=request.user)
	return render(
		request,
		'jobcards/jobcard_list.html',
		{
			'page_title': 'Job Cards',
			'headers': ['Job No', 'Customer', 'Vehicle', 'Status', 'Mechanic', 'Inspection'],
			'rows': _jobcard_rows(jobcards),
			'items': jobcards,
			'create_url': reverse('jobcards:create'),
			'kanban_url': reverse('jobcards:kanban'),
			'actions': True,
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist', 'mechanic'])
def jobcard_kanban(request):
	qs = JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic')
	if request.user.role == 'mechanic':
		qs = qs.filter(assigned_mechanic=request.user)

	columns = [
		('pending', 'Pending', 'secondary'),
		('in_progress', 'In Progress', 'primary'),
		('waiting_parts', 'Waiting Parts', 'warning'),
		('completed', 'Completed', 'success'),
		('delivered', 'Delivered', 'info'),
		('cancelled', 'Cancelled', 'danger'),
	]

	kanban_data = {code: [] for code, _, _ in columns}
	for card in qs:
		if card.status in kanban_data:
			kanban_data[card.status].append(card)

	formatted_columns = []
	for code, label, badge in columns:
		formatted_columns.append({
			'code': code,
			'label': label,
			'badge': badge,
			'cards': kanban_data[code],
			'count': len(kanban_data[code]),
		})

	return render(
		request,
		'jobcards/jobcard_kanban.html',
		{
			'page_title': 'Job Cards - Kanban Board',
			'columns': formatted_columns,
			'list_url': reverse('jobcards:dashboard'),
			'create_url': reverse('jobcards:create'),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist', 'mechanic'])
def jobcard_kanban_update(request, pk):
	if request.method != 'POST':
		return JsonResponse({'error': 'POST required'}, status=405)

	jobcard = get_object_or_404(JobCard, pk=pk)
	if request.user.role == 'mechanic' and jobcard.assigned_mechanic_id != request.user.id:
		return JsonResponse({'error': 'Unauthorized for this assigned job card'}, status=403)

	try:
		data = json.loads(request.body)
		new_status = data.get('status')
	except json.JSONDecodeError:
		new_status = request.POST.get('status')

	valid_statuses = dict(JobCard.STATUS_CHOICES)
	if new_status not in valid_statuses:
		return JsonResponse({'error': 'Invalid status'}, status=400)

	if jobcard.status != new_status:
		old_status = jobcard.status
		with transaction.atomic():
			jobcard.status = new_status
			jobcard.save(update_fields=['status', 'updated_at'])
			JobCardStatusLog.objects.create(
				job_card=jobcard,
				old_status=old_status,
				new_status=new_status,
				note=f"Status updated via Kanban Board by {request.user.get_full_name() or request.user.username}",
				changed_by=request.user,
			)

	return JsonResponse({'success': True, 'new_status': new_status, 'status_display': jobcard.get_status_display()})


@login_required
@role_required(['admin', 'manager', 'receptionist', 'mechanic', 'customer'])
def inspection_print(request, pk):
	jobcard = get_object_or_404(JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic'), pk=pk)
	inspection = get_object_or_404(Inspection.objects.select_related('inspected_by'), job_card=jobcard)

	if request.user.role == 'customer' and getattr(jobcard.customer, 'portal_user_id', None) != request.user.id:
		return redirect('accounts:customer_dashboard')

	items = [
		('engine_oil', 'Engine Oil', inspection.engine_oil),
		('coolant', 'Coolant Level', inspection.coolant),
		('brake_fluid', 'Brake Fluid', inspection.brake_fluid),
		('battery', 'Battery Condition', inspection.battery),
		('brakes', 'Brake System', inspection.brakes),
		('tires', 'Tire Condition', inspection.tires),
		('lights', 'Lights & Signals', inspection.lights),
		('suspension', 'Suspension System', inspection.suspension),
		('steering', 'Steering System', inspection.steering),
		('air_filter', 'Air Filter', inspection.air_filter),
		('transmission', 'Transmission Fluid', inspection.transmission),
		('exterior', 'Exterior Condition', inspection.exterior),
		('interior', 'Interior Condition', inspection.interior),
	]

	return render(
		request,
		'jobcards/inspection_print.html',
		{
			'job_card': jobcard,
			'inspection': inspection,
			'customer': jobcard.customer,
			'vehicle': jobcard.vehicle,
			'items': items,
		},
	)


@login_required
@role_required(['admin', 'manager', 'mechanic'])
def inspection_list(request):
	jobcards = JobCard.objects.select_related('customer', 'vehicle', 'assigned_mechanic')
	if request.user.role == 'mechanic':
		jobcards = jobcards.filter(assigned_mechanic=request.user)

	return render(
		request,
		'jobcards/inspection_list.html',
		{
			'page_title': 'Inspections',
			'rows': _inspection_rows(jobcards.order_by('-created_at')),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def vehicles_by_customer(request):
	"""AJAX endpoint: return vehicles belonging to a given customer as JSON."""
	customer_id = request.GET.get('customer_id')
	vehicles = []
	if customer_id:
		try:
			qs = Vehicle.objects.filter(customer_id=int(customer_id)).order_by('registration_number')
			vehicles = [{'id': v.pk, 'text': f"{v.registration_number} - {v.brand} {v.model_name}"} for v in qs]
		except (ValueError, TypeError):
			pass
	return JsonResponse({'vehicles': vehicles})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def jobcard_create(request):
	form = JobCardForm(request.POST or None)
	if request.method == 'POST':
		if form.is_valid():
			jobcard = form.save(commit=False)
			jobcard.created_by = request.user
			jobcard.save()
			form.save_m2m()
			messages.success(request, f'Job Card {jobcard.job_number} created successfully!')
			return redirect('jobcards:dashboard')
		else:
			messages.error(request, 'Please correct the errors in the form before saving.')
	return render(
		request,
		'jobcards/jobcard_form.html',
		{
			'page_title': 'Create Job Card',
			'form': form,
			'cancel_url': reverse('jobcards:dashboard'),
			'vehicles_url': reverse('jobcards:vehicles_by_customer'),
			'create_vehicle_url': reverse('vehicles:create'),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist', 'mechanic'])
def jobcard_edit(request, pk):
	jobcard = get_object_or_404(JobCard, pk=pk)
	if request.user.role == 'mechanic' and jobcard.assigned_mechanic_id != request.user.id:
		messages.error(request, 'You are not assigned to this job card.')
		return redirect('jobcards:dashboard')
	# Mechanics only update their work-relevant fields; full form for others.
	FormClass = MechanicJobCardUpdateForm if request.user.role == 'mechanic' else JobCardForm
	form = FormClass(request.POST or None, instance=jobcard)
	if request.method == 'POST':
		if form.is_valid():
			form.save()
			messages.success(request, f'Job Card {jobcard.job_number} updated successfully!')
			return redirect('jobcards:dashboard')
		else:
			messages.error(request, 'Please correct the errors in the form before saving.')
	ctx = {'page_title': f'Edit Job Card ({jobcard.job_number})', 'form': form, 'cancel_url': reverse('jobcards:dashboard')}
	if FormClass == JobCardForm:
		ctx['vehicles_url'] = reverse('jobcards:vehicles_by_customer')
		ctx['create_vehicle_url'] = reverse('vehicles:create')
		return render(request, 'jobcards/jobcard_form.html', ctx)
	return render(request, 'common/module_form.html', ctx)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def jobcard_delete(request, pk):
	jobcard = get_object_or_404(JobCard, pk=pk)
	if request.method == 'POST':
		job_num = jobcard.job_number
		jobcard.delete()
		messages.success(request, f'Job Card {job_num} deleted successfully.')
		return redirect('jobcards:dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': f'Job Card {jobcard.job_number}', 'cancel_url': reverse('jobcards:dashboard')})


@login_required
@role_required(['admin', 'manager', 'mechanic'])
def jobcard_status_update(request, pk):
	jobcard = get_object_or_404(JobCard, pk=pk)
	if request.user.role == 'mechanic' and jobcard.assigned_mechanic_id != request.user.id:
		return redirect('jobcards:dashboard')

	form = JobCardStatusUpdateForm(request.POST or None, initial={'status': jobcard.status})
	if request.method == 'POST' and form.is_valid():
		new_status = form.cleaned_data['status']
		note = form.cleaned_data['note']
		old_status = jobcard.status
		with transaction.atomic():
			jobcard.status = new_status
			if note:
				jobcard.work_notes = (jobcard.work_notes + '\n' if jobcard.work_notes else '') + note
			jobcard.save()
			JobCardStatusLog.objects.create(
				job_card=jobcard,
				old_status=old_status,
				new_status=new_status,
				note=note,
				changed_by=request.user,
			)
		return redirect('jobcards:dashboard')

	return render(request, 'common/module_form.html', {'page_title': f'Update {jobcard.job_number}', 'form': form, 'cancel_url': reverse('jobcards:dashboard')})


@login_required
@role_required(['admin', 'manager', 'mechanic'])
def jobcard_inspection(request, pk):
	jobcard = get_object_or_404(JobCard, pk=pk)
	if request.user.role == 'mechanic' and jobcard.assigned_mechanic_id != request.user.id:
		return redirect('jobcards:inspection-list')

	inspection = getattr(jobcard, 'inspection', None)
	form = InspectionForm(request.POST or None, request.FILES or None, instance=inspection)
	if request.method == 'POST' and form.is_valid():
		inspection = form.save(commit=False)
		inspection.job_card = jobcard
		inspection.inspected_by = request.user
		inspection.save()
		return redirect('jobcards:inspection-list')

	return render(
		request,
		'common/module_form.html',
		{
			'page_title': f'Inspection {jobcard.job_number}',
			'form': form,
			'cancel_url': reverse('jobcards:inspection-list'),
		},
	)
