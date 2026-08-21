from django.contrib import admin

from .models import Estimate, Invoice, InvoiceLine


class InvoiceLineInline(admin.TabularInline):
	model = InvoiceLine
	extra = 0


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
	list_display = ('invoice_number', 'job_card', 'status', 'total_amount', 'amount_paid', 'balance_due', 'payment_method', 'issued_at')
	list_filter = ('status', 'payment_method', 'issued_at')
	search_fields = ('invoice_number', 'job_card__job_number', 'job_card__customer__full_name', 'payment_reference')
	readonly_fields = ('balance_due',)
	inlines = [InvoiceLineInline]
	fieldsets = (
		(None, {
			'fields': ('invoice_number', 'job_card', 'status', 'notes'),
		}),
		('Amounts', {
			'fields': ('subtotal', 'tax_amount', 'total_amount'),
		}),
		('Payment', {
			'fields': ('amount_paid', 'balance_due', 'payment_method', 'payment_reference', 'paid_at'),
		}),
	)


@admin.register(InvoiceLine)
class InvoiceLineAdmin(admin.ModelAdmin):
	list_display = ('invoice', 'line_type', 'description', 'quantity', 'unit_price', 'line_total')
	list_filter = ('line_type',)
	search_fields = ('description', 'invoice__invoice_number')


@admin.register(Estimate)
class EstimateAdmin(admin.ModelAdmin):
	list_display = ('estimate_number', 'customer', 'vehicle', 'status', 'total', 'validity_date', 'created_at')
	list_filter = ('status', 'created_at')
	search_fields = ('estimate_number', 'customer__full_name', 'vehicle__registration_number')
	filter_horizontal = ('services',)

