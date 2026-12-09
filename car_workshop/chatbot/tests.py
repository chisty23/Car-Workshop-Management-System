from django.contrib.auth import get_user_model
from django.test import TestCase

from chatbot.retrieval import build_retrieval_context, detect_intents
from chatbot.services import _conversation_aware_retrieval_query, _smart_conversational_fallback


User = get_user_model()


class ChatbotRetrievalTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='tester', password='pass12345')
        self.mechanic = User.objects.create_user(username='mech', password='pass12345', role='mechanic')

    def test_detect_intents_for_inventory_question(self):
        intents = detect_intents('How many brake pads are available?')
        self.assertIn('inventory', intents)

    def test_build_retrieval_context_returns_text(self):
        result = build_retrieval_context('Show me the active repairs.')
        self.assertTrue(result.context_text)

    def test_detect_intents_for_estimate_and_summary(self):
        intents = detect_intents('Summarize JC-20260101-ABC123 and explain this estimate')
        self.assertIn('jobcard_summary', intents)
        self.assertIn('estimates', intents)

    def test_follow_up_reuses_previous_database_topic(self):
        history = [
            {'role': 'user', 'content': 'Show me the active repair jobs'},
            {'role': 'assistant', 'content': 'There are three active jobs.'},
        ]
        query = _conversation_aware_retrieval_query('Which one is most urgent?', history)
        self.assertIn('active repair jobs', query.lower())
        self.assertIn('most urgent', query.lower())

    def test_new_topic_is_not_overridden_by_old_topic(self):
        history = [{'role': 'user', 'content': 'Show me active repair jobs'}]
        query = _conversation_aware_retrieval_query('How many brake pads are in stock?', history)
        self.assertEqual(query, 'How many brake pads are in stock?')
    
    def test_general_statement_does_not_reuse_old_workshop_topic(self):
        history = [{'role': 'user', 'content': 'Show me the active repair jobs'}]
        query = _conversation_aware_retrieval_query('I have a cow', history)
        self.assertEqual(query, 'I have a cow')

    def test_general_fallback_does_not_dump_workshop_records(self):
        answer = _smart_conversational_fallback(
            'I have a cow',
            'Customer: unrelated customer record',
            'receptionist',
        )
        self.assertNotIn('unrelated customer record', answer)
        self.assertEqual(answer, 'Oh, nice! Tell me more.')

    def test_mechanic_cannot_get_billing_context(self):
        result = build_retrieval_context('Show invoice total for customer', role='mechanic')
        self.assertIn('restricted', result.context_text.lower())
