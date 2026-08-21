from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.decorators import role_required
from jobcards.models import JobCard
from vehicles.models import Vehicle

from .forms import EstimateForm, InvoiceForm, RecordPaymentForm
from .models import Estimate, Invoice


def _invoice_rows(invoices):
	return [
		{
			'cells': [
				invoice.invoice_number,
				invoice.job_card.job_number,
				invoice.get_status_display(),
				f"${invoice.total_amount:.2f}",
				f"${invoice.amount_paid:.2f}",
				f"${invoice.balance_due:.2f}",
				invoice.issued_at.strftime('%Y-%m-%d'),
			],
			'edit_url': reverse('billing:edit', args=[invoice.pk]),
			'delete_url': reverse('billing:delete', args=[invoice.pk]),
			'print_url': reverse('billing:invoice_print', args=[invoice.pk]),
			'pay_url': reverse('billing:record_payment', args=[invoice.pk]),
		}
		for invoice in invoices
	]


def _estimate_rows(estimates):
	return [
		{
			'cells': [estimate.estimate_number, estimate.customer.full_name, estimate.vehicle.registration_number, estimate.get_status_display(), f"${estimate.total:.2f}", estimate.validity_date or '-'],
			'edit_url': reverse('billing:estimate_edit', args=[estimate.pk]),
			'delete_url': reverse('billing:estimate_delete', args=[estimate.pk]),
			'print_url': reverse('billing:estimate_print', args=[estimate.pk]),
			'approve_url': reverse('billing:estimate_approve', args=[estimate.pk]),
			'reject_url': reverse('billing:estimate_reject', args=[estimate.pk]),
			'convert_url': reverse('billing:estimate_convert', args=[estimate.pk]),
		}
		for estimate in estimates
	]


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def billing_overview(request):
	invoices = Invoice.objects.select_related('job_card', 'job_card__customer', 'job_card__vehicle')
	return render(
		request,
		'billing/invoice_list.html',
		{
			'page_title': 'Invoices',
			'headers': ['Invoice No', 'Job Card', 'Status', 'Total', 'Paid', 'Balance', 'Issued'],
			'rows': _invoice_rows(invoices),
			'items': invoices,
			'create_url': reverse('billing:create'),
			'actions': True,
		},
	)



@login_required
@role_required(['admin', 'manager', 'receptionist'])
def invoice_create(request):
	form = InvoiceForm(request.POST or None)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('billing:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Create invoice', 'form': form, 'cancel_url': reverse('billing:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def invoice_edit(request, pk):
	invoice = get_object_or_404(Invoice, pk=pk)
	form = InvoiceForm(request.POST or None, instance=invoice)
	if request.method == 'POST' and form.is_valid():
		form.save()
		return redirect('billing:dashboard')
	return render(request, 'common/module_form.html', {'page_title': 'Edit invoice', 'form': form, 'cancel_url': reverse('billing:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def invoice_delete(request, pk):
	invoice = get_object_or_404(Invoice, pk=pk)
	if request.method == 'POST':
		invoice.delete()
		return redirect('billing:dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': 'invoice', 'cancel_url': reverse('billing:dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def record_payment(request, pk):
	invoice = get_object_or_404(Invoice.objects.select_related('job_card__customer', 'job_card__vehicle'), pk=pk)
	if request.method == 'POST':
		form = RecordPaymentForm(request.POST)
		if form.is_valid():
			pay_amount = form.cleaned_data['payment_amount']
			invoice.amount_paid += pay_amount
			invoice.payment_method = form.cleaned_data['payment_method']
			if form.cleaned_data['payment_reference']:
				invoice.payment_reference = form.cleaned_data['payment_reference']
			invoice.save()
			messages.success(request, f"Payment of ${pay_amount:.2f} recorded for {invoice.invoice_number}.")
			return redirect('billing:dashboard')
	else:
		form = RecordPaymentForm(initial={'payment_amount': invoice.balance_due})

	return render(
		request,
		'billing/record_payment.html',
		{
			'page_title': f"Record Payment - {invoice.invoice_number}",
			'invoice': invoice,
			'form': form,
			'cancel_url': reverse('billing:dashboard'),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist', 'customer', 'mechanic'])
def invoice_print(request, pk):
	invoice = get_object_or_404(Invoice.objects.select_related('job_card', 'job_card__customer', 'job_card__vehicle', 'job_card__assigned_mechanic').prefetch_related('lines'), pk=pk)

	if request.user.role == 'customer' and getattr(invoice.job_card.customer, 'portal_user_id', None) != request.user.id:
		return redirect('accounts:customer_dashboard')

	return render(
		request,
		'billing/invoice_print.html',
		{
			'invoice': invoice,
			'job_card': invoice.job_card,
			'customer': invoice.job_card.customer,
			'vehicle': invoice.job_card.vehicle,
			'lines': invoice.lines.all(),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist', 'customer', 'mechanic'])
def estimate_print(request, pk):
	estimate = get_object_or_404(Estimate.objects.select_related('customer', 'vehicle', 'job_card', 'created_by').prefetch_related('services'), pk=pk)

	if request.user.role == 'customer' and getattr(estimate.customer, 'portal_user_id', None) != request.user.id:
		return redirect('accounts:customer_dashboard')

	return render(
		request,
		'billing/estimate_print.html',
		{
			'estimate': estimate,
			'customer': estimate.customer,
			'vehicle': estimate.vehicle,
			'services': estimate.services.all(),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def estimate_list(request):
	estimates = Estimate.objects.select_related('customer', 'vehicle', 'job_card').order_by('-created_at')
	return render(
		request,
		'billing/estimate_list.html',
		{
			'page_title': 'Estimates',
			'headers': ['Number', 'Customer', 'Vehicle', 'Status', 'Total', 'Validity'],
			'rows': _estimate_rows(estimates),
			'items': estimates,
			'create_url': reverse('billing:estimate_create'),
			'actions': True,
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def estimate_customer_resources(request):
	"""AJAX endpoint: return vehicles and active job cards for a given customer."""
	customer_id = request.GET.get('customer_id')
	vehicles = []
	job_cards = []
	if customer_id:
		try:
			cid = int(customer_id)
			v_qs = Vehicle.objects.filter(customer_id=cid).order_by('registration_number')
			vehicles = [{'id': v.pk, 'text': f"{v.registration_number} - {v.brand} {v.model_name}"} for v in v_qs]
			jc_qs = JobCard.objects.filter(customer_id=cid).exclude(status__in=['cancelled', 'delivered']).order_by('-created_at')
			job_cards = [{'id': j.pk, 'text': f"{j.job_number} ({j.vehicle.registration_number}) - {j.get_status_display()}"} for j in jc_qs]
		except (ValueError, TypeError):
			pass
	return JsonResponse({'vehicles': vehicles, 'job_cards': job_cards})


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def estimate_create(request):
	form = EstimateForm(request.POST or None)
	if request.method == 'POST':
		if form.is_valid():
			estimate = form.save(commit=False)
			estimate.created_by = request.user
			estimate.save()
			form.save_m2m()
			estimate.recalculate_totals()
			estimate.save(update_fields=['subtotal', 'total'])
			messages.success(request, f"Estimate {estimate.estimate_number} created successfully!")
			return redirect('billing:estimate_dashboard')
		else:
			messages.error(request, "Please correct the errors in the estimate form before saving.")
	return render(
		request,
		'billing/estimate_form.html',
		{
			'page_title': 'Create Estimate',
			'form': form,
			'cancel_url': reverse('billing:estimate_dashboard'),
			'customer_resources_url': reverse('billing:customer_resources'),
			'create_vehicle_url': reverse('vehicles:create'),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def estimate_edit(request, pk):
	estimate = get_object_or_404(Estimate, pk=pk)
	form = EstimateForm(request.POST or None, instance=estimate)
	if request.method == 'POST':
		if form.is_valid():
			estimate = form.save()
			estimate.recalculate_totals()
			estimate.save(update_fields=['subtotal', 'total', 'updated_at'])
			messages.success(request, f"Estimate {estimate.estimate_number} updated successfully!")
			return redirect('billing:estimate_dashboard')
		else:
			messages.error(request, "Please correct the errors in the estimate form before saving.")
	return render(
		request,
		'billing/estimate_form.html',
		{
			'page_title': f'Edit Estimate ({estimate.estimate_number})',
			'form': form,
			'estimate': estimate,
			'cancel_url': reverse('billing:estimate_dashboard'),
			'customer_resources_url': reverse('billing:customer_resources'),
			'create_vehicle_url': reverse('vehicles:create'),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def estimate_delete(request, pk):
	estimate = get_object_or_404(Estimate, pk=pk)
	if request.method == 'POST':
		num = estimate.estimate_number
		estimate.delete()
		messages.success(request, f"Estimate {num} deleted successfully.")
		return redirect('billing:estimate_dashboard')
	return render(request, 'common/module_confirm_delete.html', {'page_title': f'Estimate {estimate.estimate_number}', 'cancel_url': reverse('billing:estimate_dashboard')})


@login_required
@role_required(['admin', 'manager', 'receptionist', 'customer'])
def estimate_approve(request, pk):
	estimate = get_object_or_404(Estimate, pk=pk)
	if request.user.role == 'customer' and getattr(estimate.customer, 'portal_user_id', None) != request.user.id:
		return redirect('accounts:customer_dashboard')
	estimate.status = Estimate.STATUS_APPROVED
	estimate.rejection_reason = ''
	estimate.approved_at = estimate.approved_at or timezone.now()
	estimate.save(update_fields=['status', 'rejection_reason', 'approved_at', 'updated_at'])
	messages.success(request, f"Estimate {estimate.estimate_number} marked as Approved.")
	return redirect('billing:estimate_dashboard' if request.user.role != 'customer' else 'accounts:customer_estimates')


@login_required
@role_required(['admin', 'manager', 'receptionist', 'customer'])
def estimate_reject(request, pk):
	estimate = get_object_or_404(Estimate, pk=pk)
	if request.user.role == 'customer' and getattr(estimate.customer, 'portal_user_id', None) != request.user.id:
		return redirect('accounts:customer_dashboard')
	reason = request.POST.get('reason', '').strip() if request.method == 'POST' else ''
	estimate.status = Estimate.STATUS_REJECTED
	estimate.rejection_reason = reason
	estimate.save(update_fields=['status', 'rejection_reason', 'updated_at'])
	messages.info(request, f"Estimate {estimate.estimate_number} marked as Rejected.")
	return redirect('billing:estimate_dashboard' if request.user.role != 'customer' else 'accounts:customer_estimates')


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def estimate_convert(request, pk):
	estimate = get_object_or_404(Estimate.objects.prefetch_related('services'), pk=pk)
	if estimate.status != Estimate.STATUS_APPROVED:
		messages.error(request, 'Only approved estimates can be converted.')
		return redirect('billing:estimate_dashboard')

	job_card = estimate.job_card
	if job_card is None:
		job_card = JobCard.objects.create(
			customer=estimate.customer,
			vehicle=estimate.vehicle,
			created_by=request.user,
			complaint=estimate.notes or 'Created from approved estimate',
			estimated_cost=estimate.total,
		)
		estimate.job_card = job_card

	if estimate.services.exists():
		job_card.services.add(*estimate.services.all())

	job_card.estimated_cost = estimate.total
	job_card.save(update_fields=['estimated_cost', 'updated_at'])

	estimate.status = Estimate.STATUS_CONVERTED
	estimate.save(update_fields=['status', 'job_card', 'updated_at'])

	return redirect('jobcards:edit', pk=job_card.pk)
