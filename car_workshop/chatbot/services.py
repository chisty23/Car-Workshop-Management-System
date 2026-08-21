from __future__ import annotations

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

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
        raise RuntimeError('OpenRouter returned no completion choices.')

    message = choices[0].get('message') or {}
    answer = message.get('content', '').strip()
    if not answer:
        raise RuntimeError('OpenRouter returned an empty answer.')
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
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        raise RuntimeError('OPENROUTER_API_KEY is not configured.')

    payload = {
        'model': os.getenv('OPENROUTER_MODEL', 'openai/gpt-4o-mini'),
        'messages': _build_messages(question, context_text),
        'temperature': 0.2,
    }
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'HTTP-Referer': os.getenv('OPENROUTER_APP_URL', 'http://localhost:8000'),
        'X-Title': os.getenv('OPENROUTER_APP_NAME', 'Car Workshop Management System'),
    }
    return _post_chat_completion(OPENROUTER_URL, api_key, payload, headers)


def _fallback_answer(question: str, context_text: str) -> str:
    lowered_question = question.lower()
    if 'inventory' in lowered_question or 'stock' in lowered_question or 'part' in lowered_question:
        if 'No parts are currently below their reorder level' in context_text:
            return 'No parts are currently below their reorder level, so the inventory looks healthy right now.'
        if 'Relevant inventory records:' in context_text:
            return context_text

    if 'No matching' in context_text or 'No directly relevant' in context_text:
        return 'I do not know based on the available workshop data.'

    return context_text


def answer_question(question: str, user) -> tuple[str, ChatHistory]:
    retrieval = build_retrieval_context(question, getattr(user, 'role', 'admin'))

    try:
        if os.getenv('OPENAI_API_KEY'):
            answer = _call_openai(question, retrieval.context_text)
        else:
            answer = _call_openrouter(question, retrieval.context_text)
    except (RuntimeError, HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError):
        answer = _fallback_answer(question, retrieval.context_text)

    with transaction.atomic():
        history = ChatHistory.objects.create(user=user, message=question, response=answer)

    return answer, history
