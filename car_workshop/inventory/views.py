from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.decorators import role_required

from .forms import PartForm, StockMovementForm
from .models import Part, StockMovement


def _part_rows(parts):
	return [
		{
			'cells': [part.part_number, part.name, part.quantity_on_hand, part.reorder_level, part.unit_cost],
			'edit_url': reverse('inventory:edit-part', args=[part.pk]),
			'delete_url': reverse('inventory:delete-part', args=[part.pk]),
		}
		for part in parts
	]


def _movement_rows(movements):
	return [
		{
			'cells': [movement.part.part_number, movement.get_movement_type_display(), movement.quantity, movement.reference or '-', movement.created_at],
			'edit_url': reverse('inventory:edit-movement', args=[movement.pk]),
			'delete_url': reverse('inventory:delete-movement', args=[movement.pk]),
		}
		for movement in movements
	]


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def inventory_overview(request):
	parts = Part.objects.order_by('name')
	low_stock_count = parts.filter(quantity_on_hand__lte=F('reorder_level')).count()
	return render(request, 'common/module_list.html', {'page_title': 'Inventory Parts', 'headers': ['Part No', 'Name', 'On Hand', 'Reorder', 'Cost'], 'rows': _part_rows(parts), 'items': parts, 'create_url': reverse('inventory:create-part'), 'actions': True})


@login_required
@role_required(['mechanic'])
def mechanic_parts_catalog(request):
	"""Read-only parts catalog for mechanics — no create/edit/delete actions."""
	parts = Part.objects.filter(is_active=True).order_by('name')
	rows = [
		{
			'cells': [part.part_number, part.name, part.quantity_on_hand, part.reorder_level, part.unit_cost],
		}
		for part in parts
	]
	return render(request, 'common/module_list.html', {
		'page_title': 'Parts Catalog',
		'headers': ['Part No', 'Name', 'On Hand', 'Reorder Level', 'Unit Cost'],
		'rows': rows,
		'items': parts,
		'actions': False,
	})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def part_create(request):
	form = PartForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('inventory:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Create part', 'form': form, 'cancel_url': reverse('inventory:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def part_edit(request, pk):
	part = get_object_or_404(Part, pk=pk)
	form = PartForm(request.POST or None, instance=part)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('inventory:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Edit part', 'form': form, 'cancel_url': reverse('inventory:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def part_delete(request, pk):
	part = get_object_or_404(Part, pk=pk)
	if request.method == 'POST':
		part.delete()
		return redirect('inventory:dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': 'part', 'cancel_url': reverse('inventory:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def movement_list(request):
	movements = StockMovement.objects.select_related('part').order_by('-created_at')
	return render(request, 'common/module_list.html', {'page_title': 'Stock Movements', 'headers': ['Part', 'Type', 'Qty', 'Reference', 'When'], 'rows': _movement_rows(movements), 'create_url': reverse('inventory:create-movement'), 'actions': True})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def movement_create(request):
	form = StockMovementForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		movement = form.save(commit=False)
		movement.recorded_by = request.user
		movement.save()
		return redirect('inventory:movement-list')
	return render(request, 'common/module_form.html', {'page_title': 'Create movement', 'form': form, 'cancel_url': reverse('inventory:movement-list')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def movement_edit(request, pk):
	movement = get_object_or_404(StockMovement, pk=pk)
	form = StockMovementForm(request.POST or None, instance=movement)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('inventory:movement-list')
	return render(request, 'common/module_form.html', {'page_title': 'Edit movement', 'form': form, 'cancel_url': reverse('inventory:movement-list')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def movement_delete(request, pk):
	movement = get_object_or_404(StockMovement, pk=pk)
	if request.method == 'POST':
		movement.delete()
		return redirect('inventory:movement-list')
	return render(request, 'common/module_confirm_delete.html', {'page_title': 'stock movement', 'cancel_url': reverse('inventory:movement-list')})
