from django.contrib.auth import get_user_model
from django.test import TestCase

from chatbot.retrieval import build_retrieval_context, detect_intents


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

    def test_mechanic_cannot_get_billing_context(self):
        result = build_retrieval_context('Show invoice total for customer', role='mechanic')
        self.assertIn('restricted', result.context_text.lower())
