from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.decorators import role_required

from .forms import ServiceForm
from .models import Service


def _service_rows(services):
	return [
		{
			'cells': [service.code, service.name, service.standard_price, 'Active' if service.is_active else 'Inactive'],
			'edit_url': reverse('services:edit', args=[service.pk]),
			'delete_url': reverse('services:delete', args=[service.pk]),
		}
		for service in services
	]


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def service_list(request):
	services = Service.objects.order_by('name')
	return render(request, 'common/module_list.html', {'page_title': 'Services', 'headers': ['Code', 'Name', 'Price', 'Status'], 'rows': _service_rows(services), 'items': services, 'create_url': reverse('services:create'), 'actions': True})


@login_required
@role_required(['admin', 'manager'])
def service_create(request):
	form = ServiceForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('services:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Create service', 'form': form, 'cancel_url': reverse('services:dashboard')})


@login_required
@role_required(['admin', 'manager'])
def service_edit(request, pk):
	service = get_object_or_404(Service, pk=pk)
	form = ServiceForm(request.POST or None, instance=service)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('services:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Edit service', 'form': form, 'cancel_url': reverse('services:dashboard')})


@login_required
@role_required(['admin', 'manager'])
def service_delete(request, pk):
	service = get_object_or_404(Service, pk=pk)
	if request.method == 'POST':
		service.delete()
		return redirect('services:dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': 'service', 'cancel_url': reverse('services:dashboard')})
