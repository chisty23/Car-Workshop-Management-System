from __future__ import annotations

import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse

from accounts.decorators import role_required
from reports.insights import get_upcoming_service_reminders

from .models import ChatHistory
from .services import answer_question


ALLOWED_ROLES = ['admin', 'manager', 'receptionist', 'mechanic']


@login_required
@role_required(ALLOWED_ROLES)
def chatbot_page(request):
    history = ChatHistory.objects.filter(user=request.user).order_by('created_at')[:30]
    role = getattr(request.user, 'role', 'admin')
    scope_map = {
        'admin': 'Full workshop intelligence, finance, inventory, maintenance alerts, and repair trends.',
        'manager': 'Operational analytics, inventory, mechanics, and maintenance alerts.',
        'receptionist': 'Customers, vehicles, job status, and service reminders.',
        'mechanic': 'Assigned repairs, diagnostics, recalls, TSBs, and repair manuals.',
    }
    return render(
        request,
        'chatbot/chatbot.html',
        {
            'page_title': 'AI Workshop Assistant',
            'chat_history': history,
            'chatbot_ask_url': reverse('chatbot:ask'),
            'assistant_scope': scope_map.get(role, scope_map['receptionist']),
            'recent_reminders': get_upcoming_service_reminders()[:4],
            'role': role,
        },
    )



@login_required
@role_required(ALLOWED_ROLES)
def chatbot_history(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed.'}, status=405)

    records = ChatHistory.objects.filter(user=request.user).order_by('-created_at')[:20]
    history = [
        {
            'question': item.message,
            'answer': item.response,
            'created_at': item.created_at.isoformat(),
        }
        for item in reversed(list(records))
    ]
    return JsonResponse({'history': history})


@login_required
@role_required(ALLOWED_ROLES)
def chatbot_ask(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed.'}, status=405)

    if request.content_type and 'application/json' in request.content_type:
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON payload.'}, status=400)
    else:
        payload = request.POST

    question = (payload.get('question') or payload.get('message') or '').strip()
    if not question:
        return JsonResponse({'error': 'Question is required.'}, status=400)

    try:
        answer, history = answer_question(question, request.user)
    except RuntimeError as exc:
        return JsonResponse({'error': str(exc)}, status=503)

    return JsonResponse(
        {
            'id': history.id,
            'question': history.message,
            'answer': history.response,
            'created_at': history.created_at.isoformat(),
        }
    )
