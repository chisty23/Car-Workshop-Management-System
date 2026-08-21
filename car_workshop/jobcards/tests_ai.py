from decimal import Decimal
from django.test import TestCase

from jobcards.ai_estimator import estimate_job_parameters
from jobcards.ai_translator import translate_mechanic_notes


class AITranslatorAndEstimatorTests(TestCase):
    def test_translator_converts_jargon(self):
        jargon = "Replaced brake pads and flushed hydraulic fluid lines"
        result = translate_mechanic_notes(jargon)
        self.assertIn("Braking system", result)

    def test_estimator_parses_complaint(self):
        complaint = "Brake noise when stopping and oil leak"
        res = estimate_job_parameters(complaint)
        self.assertTrue(res['suggested_labor_hours'] >= Decimal('2.00'))
        self.assertIn("Brake", res['ai_summary'])
