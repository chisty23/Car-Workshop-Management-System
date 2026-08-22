from __future__ import annotations

import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.db import transaction

from .models import ChatHistory
from .prompts import SYSTEM_PROMPT
from .retrieval import build_retrieval_context


OPENROUTER_URL = 'https://openrouter.ai/api/v1/chat/completions'
OPENAI_URL = 'https://api.openai.com/v1/chat/completions'


def _build_messages(question: str, context_text: str) -> list[dict[str, str]]:
    return [
        {'role': 'system', 'content': SYSTEM_PROMPT},
        {
            'role': 'user',
            'content': (
                'Use the following database context to answer the user question. '
                'Prefer a direct, natural response with the most relevant facts first. '
                'If there are multiple matching records, summarize them clearly.\n\n'
                f'Database context:\n{context_text}\n\n'
                f'User question: {question}'
            ),
        },
    ]


def _post_chat_completion(url: str, api_key: str, payload: dict[str, object], headers: dict[str, str]) -> str:
    request = Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers=headers,
        method='POST',
    )

    with urlopen(request, timeout=45) as response:
        data = json.loads(response.read().decode('utf-8'))

    choices = data.get('choices') or []
    if not choices:
        raise RuntimeError('AI provider returned no completion choices.')

    message = choices[0].get('message') or {}
    answer = message.get('content', '').strip()
    if not answer:
        raise RuntimeError('AI provider returned an empty answer.')
    return answer


def _call_openai(question: str, context_text: str) -> str:
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        raise RuntimeError('OPENAI_API_KEY is not configured.')

    payload = {
        'model': os.getenv('OPENAI_MODEL', 'gpt-4o-mini'),
        'messages': _build_messages(question, context_text),
        'temperature': 0.2,
    }
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    }
    return _post_chat_completion(OPENAI_URL, api_key, payload, headers)


def _call_openrouter(question: str, context_text: str) -> str:
    api_key = os.getenv('OPENROUTER_API_KEY') or getattr(settings, 'OPENROUTER_API_KEY', '')
    if not api_key:
        raise RuntimeError('OPENROUTER_API_KEY is not configured.')

    payload = {
        'model': os.getenv('OPENROUTER_MODEL', getattr(settings, 'OPENROUTER_MODEL', 'openai/gpt-4o-mini')),
        'messages': _build_messages(question, context_text),
        'temperature': 0.2,
    }


    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'HTTP-Referer': os.getenv('OPENROUTER_APP_URL', 'https://car-workshop-system.onrender.com'),
        'X-Title': os.getenv('OPENROUTER_APP_NAME', 'Car Workshop Management System'),
    }
    return _post_chat_completion(OPENROUTER_URL, api_key, payload, headers)


def _call_gemini(question: str, context_text: str) -> str:
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise RuntimeError('GEMINI_API_KEY is not configured.')

    model_name = os.getenv('GEMINI_MODEL', 'gemini-1.5-flash')
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"

    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Database Context:\n{context_text}\n\n"
        f"User Question: {question}"
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2}
    }

    headers = {"Content-Type": "application/json"}
    request = Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')

    with urlopen(request, timeout=45) as response:
        data = json.loads(response.read().decode('utf-8'))

    candidates = data.get('candidates') or []
    if candidates:
        parts = candidates[0].get('content', {}).get('parts', [])
        if parts and 'text' in parts[0]:
            return parts[0]['text'].strip()

    raise RuntimeError('Gemini API returned an unexpected response structure.')


def _smart_conversational_fallback(question: str, context_text: str, role: str) -> str:
    """Provides high quality, natural responses even when external AI API keys are not supplied."""
    q = question.strip().lower()

    # Greetings
    greetings = ['hlw', 'hello', 'hi', 'hey', 'salam', 'assalamu alaikum', 'good morning', 'good evening', 'who are you', 'help']
    if any(q.startswith(g) or q == g for g in greetings) or len(q) <= 3:
        role_title = role.capitalize() if role else 'Team Member'
        return (
            f"Hello {role_title}! 👋 I am your **Workshop AI Assistant**.\n\n"
            "I have live access to workshop operations, job cards, parts inventory, customer records, and service reminders.\n\n"
            "**Here are a few questions you can ask me:**\n"
            "• *\"What is our current revenue and profit this month?\"*\n"
            "• *\"Which parts are running low in stock?\"*\n"
            "• *\"What are the active repair jobs and mechanic workloads?\"*\n"
            "• *\"Show me upcoming service reminders for vehicles.\"*"
        )

    # Low Stock / Inventory query
    if any(kw in q for kw in ['inventory', 'stock', 'part', 'reorder', 'low stock']):
        if 'No parts are currently below their reorder level' in context_text:
            return "✅ **Inventory Status**: All parts are currently well-stocked above their minimum reorder thresholds."
        # Format inventory lines nicely
        lines = [line.strip() for line in context_text.split('\n') if line.strip() and not line.startswith('Historical')]
        return "📦 **Inventory Overview**:\n\n" + "\n".join(f"• {line}" for line in lines[:6])

    # Revenue / Financials query
    if any(kw in q for kw in ['revenue', 'profit', 'sales', 'financial', 'income', 'earning']):
        lines = [line.strip() for line in context_text.split('\n') if line.strip() and ('revenue' in line.lower() or 'profit' in line.lower() or 'trend' in line.lower())]
        if lines:
            return "📊 **Financial & Operational Trends**:\n\n" + "\n".join(f"• {l}" for l in lines)

    # Jobs / Mechanic query
    if any(kw in q for kw in ['job', 'mechanic', 'workload', 'repair', 'active']):
        lines = [line.strip() for line in context_text.split('\n') if line.strip() and not line.startswith('Historical')]
        if lines:
            return "🔧 **Workload & Repair Operations**:\n\n" + "\n".join(f"• {l}" for l in lines[:6])

    # Reminders query
    if any(kw in q for kw in ['reminder', 'maintenance', 'due', 'overdue']):
        lines = [line.strip() for line in context_text.split('\n') if line.strip() and ('reminder' in line.lower() or 'maintenance' in line.lower() or 'priority' in line.lower())]
        if lines:
            return "🔔 **Upcoming Service Reminders**:\n\n" + "\n".join(f"• {l}" for l in lines)

    # General context cleaning (filter out raw match headers)
    cleaned = re.sub(r'Historical knowledge index matches:\s*', '', context_text).strip()
    if cleaned and not cleaned.startswith('No matching'):
        return f"Here is the workshop information regarding your request:\n\n{cleaned}"

    return (
        f"I searched the workshop database for **'{question}'**, but couldn't find a direct record. "
        "Try asking about *revenue trends*, *low stock parts*, *mechanic workloads*, or *service reminders*."
    )


def answer_question(question: str, user) -> tuple[str, ChatHistory]:
    role = getattr(user, 'role', 'admin')
    retrieval = build_retrieval_context(question, role)

    answer = None
    # 1. Try OpenRouter (if key configured)
    openrouter_key = os.getenv('OPENROUTER_API_KEY') or getattr(settings, 'OPENROUTER_API_KEY', '')
    if openrouter_key:
        try:
            answer = _call_openrouter(question, retrieval.context_text)
        except Exception:
            answer = None


    # 2. Try OpenAI if key exists
    if not answer and os.getenv('OPENAI_API_KEY'):
        try:
            answer = _call_openai(question, retrieval.context_text)
        except Exception:
            answer = None

    # 3. Try Gemini API if key exists
    if not answer and os.getenv('GEMINI_API_KEY'):
        try:
            answer = _call_gemini(question, retrieval.context_text)
        except Exception:
            answer = None


    # 4. Fallback to smart natural language assistant
    if not answer:
        answer = _smart_conversational_fallback(question, retrieval.context_text, role)

    with transaction.atomic():
        history = ChatHistory.objects.create(user=user, message=question, response=answer)

    return answer, history
