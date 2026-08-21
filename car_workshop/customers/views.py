from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.decorators import role_required

from .forms import CustomerForm
from .models import Customer


def _customer_rows(customers):
	return [
		{
			'cells': [customer.full_name, customer.phone_number, customer.email or '-', customer.address or '-'],
			'edit_url': reverse('customers:edit', args=[customer.pk]),
			'delete_url': reverse('customers:delete', args=[customer.pk]),
		}
		for customer in customers
	]


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def customer_list(request):
	query = request.GET.get('q', '').strip()
	customers = Customer.objects.all()
	if query:
		customers = customers.filter(Q(full_name__icontains=query) | Q(phone_number__icontains=query))
	customers = customers.order_by('full_name')

	return render(
		request,
		'common/module_list.html',
		{
			'page_title': 'Customers',
			'headers': ['Name', 'Phone', 'Email', 'Address'],
			'rows': _customer_rows(customers),
			'items': customers,
			'create_url': reverse('customers:create'),
			'actions': True,
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def customer_create(request):
	form = CustomerForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('customers:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Create customer', 'form': form, 'cancel_url': reverse('customers:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def customer_edit(request, pk):
	customer = get_object_or_404(Customer, pk=pk)
	form = CustomerForm(request.POST or None, instance=customer)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('customers:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Edit customer', 'form': form, 'cancel_url': reverse('customers:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def customer_delete(request, pk):
	customer = get_object_or_404(Customer, pk=pk)
	if request.method == 'POST':
		customer.delete()
		return redirect('customers:dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': 'customer', 'cancel_url': reverse('customers:dashboard')})
