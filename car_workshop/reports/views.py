from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.decorators import role_required
from .insights import build_reports_context, get_upcoming_service_reminders


@login_required
@role_required(['admin', 'manager'])
def reports_overview(request):
	return render(request, 'reports/overview.html', build_reports_context())


@login_required
@role_required(['admin', 'manager', 'receptionist'])
def reminders_center(request):
	return render(
		request,
		'reports/reminders_center.html',
		{
			'page_title': 'Service Reminders Center',
			'page_summary': 'Automated maintenance tracking for customer vehicles due for service.',
			'reminders': get_upcoming_service_reminders(),
		},
	)


@login_required
@role_required(['admin', 'manager', 'receptionist', 'mechanic', 'customer'])
def project_overview_pdf(request):
	return render(request, 'reports/project_overview_print.html')
