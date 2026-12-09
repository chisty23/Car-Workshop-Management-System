from django.contrib.auth import get_user_model
from django.test import TestCase

from chatbot.retrieval import build_retrieval_context, detect_intents
from chatbot.database_queries import execute_read_query, execute_read_queries, queryable_schema
from chatbot.services import _conversation_aware_retrieval_query, _smart_conversational_fallback
from chatbot.knowledge import search_knowledge
from chatbot.models import KnowledgeDocument
from customers.models import Customer
from vehicles.models import Vehicle
from jobcards.models import JobCard


User = get_user_model()


class ChatbotRetrievalTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='tester', password='pass12345')
        self.mechanic = User.objects.create_user(username='mech', password='pass12345', role='mechanic')
        self.other_mechanic = User.objects.create_user(username='other_mech', password='pass12345', role='mechanic')

    def test_ordinary_question_with_ever_is_not_misclassified_as_ev(self):
        self.assertEqual(detect_intents('Have you ever been to BD?'), ['general'])

    def test_ev_as_standalone_term_is_still_detected_as_news(self):
        self.assertIn('news', detect_intents('Tell me about EV recalls'))


    def test_detect_intents_for_inventory_question(self):
        intents = detect_intents('How many brake pads are available?')
        self.assertIn('inventory', intents)

    def test_knowledge_search_ranks_matching_workshop_document(self):
        matching = KnowledgeDocument.objects.create(
            source_app='inventory', source_model='Part', source_object_id='1',
            title='Cabin Air Filter',
            content='Filters dust and pollen from air entering the passenger cabin.',
            metadata={'kind': 'part'}, embedding=[], content_hash='a' * 64,
        )
        KnowledgeDocument.objects.create(
            source_app='inventory', source_model='Part', source_object_id='2',
            title='Brake Pad',
            content='Ceramic brake pad for vehicle braking systems.',
            metadata={'kind': 'part'}, embedding=[], content_hash='b' * 64,
        )
        results = search_knowledge('Which part filters air inside the passenger cabin?', allowed_kinds={'part'})
        self.assertTrue(results)
        self.assertEqual(results[0].id, matching.id)

    def test_knowledge_search_respects_role_document_scope(self):
        KnowledgeDocument.objects.create(
            source_app='billing', source_model='Invoice', source_object_id='1',
            title='Invoice 100', content='Customer payment total',
            metadata={'kind': 'invoice'}, embedding=[], content_hash='c' * 64,
        )
        results = search_knowledge('customer payment invoice total', allowed_kinds={'jobcard', 'vehicle'})
        self.assertEqual(results, [])

    def test_build_retrieval_context_returns_text(self):
        result = build_retrieval_context('Show me the active repairs.')
        self.assertTrue(result.context_text)

    def test_revenue_and_sales_questions_trigger_analytics(self):
        for question in ('What is this month revenue?', 'Tell me about this months sales', 'Show monthly sales'):
            self.assertIn('analytics', detect_intents(question))

    def test_manager_revenue_question_gets_calendar_month_context(self):
        result = build_retrieval_context('What is the revenue this month?', role='manager')
        self.assertIn('Current calendar month', result.context_text)
        self.assertIn('Paid invoices this month: 0', result.context_text)
 
    def test_manager_can_get_total_active_mechanic_count(self):
        result = build_retrieval_context('How many mechanics are there?', role='manager')
        self.assertIn('Total mechanics: 2', result.context_text)
        self.assertIn('Active mechanics: 2', result.context_text)

    def test_mechanic_count_includes_inactive_accounts_separately(self):
        self.other_mechanic.is_active = False
        self.other_mechanic.save(update_fields=['is_active'])
        result = build_retrieval_context('How many technicians do we have?', role='manager')
        self.assertIn('Total mechanics: 2', result.context_text)
        self.assertIn('Active mechanics: 1', result.context_text)
        self.assertIn('Inactive mechanic accounts: 1', result.context_text)


    def test_plural_customer_question_is_recognized_as_workshop_data(self):
        self.assertIn('customers', detect_intents('Show me all customers'))

    def test_manager_customer_directory_retrieval_includes_customer_records(self):
        Customer.objects.create(
            full_name='Ayesha Rahman',
            phone_number='01711112222',
            email='ayesha@example.com',
        )
        from chatbot.retrieval import build_retrieval_context
        result = build_retrieval_context('Show me all customers', role='manager')
        self.assertIn('Ayesha Rahman', result.context_text)
        self.assertIn('01711112222', result.context_text)

    def test_live_query_reads_customer_records(self):
        customer = Customer.objects.create(
            full_name='Ayesha Rahman',
            phone_number='01711112222',
            email='ayesha@example.com',
        )
        import json
        result = execute_read_query({
            'model': 'customers',
            'fields': ['full_name', 'phone_number', 'email'],
            'filters': [{'field': 'full_name', 'lookup': 'icontains', 'value': 'Ayesha'}],
            'limit': 10,
        }, 'manager')
        payload = json.loads(result)
        self.assertEqual(payload['matching_records'], 1)
        self.assertEqual(payload['rows'][0]['full_name'], customer.full_name)

    def test_live_query_can_return_multiple_role_checked_result_sets(self):
        self._create_jobcard(self.mechanic, 'DHA-4001')
        import json
        result = execute_read_queries({
            'queries': [
                {'model': 'customers', 'fields': ['full_name'], 'limit': 10},
                {'model': 'vehicles', 'fields': ['registration_number', 'brand'], 'limit': 10},
            ],
        }, 'manager')
        payload = json.loads(result)
        self.assertEqual(len(payload['query_results']), 2)
        self.assertEqual(payload['query_results'][0]['database'], 'customers')
        self.assertEqual(payload['query_results'][1]['database'], 'vehicles')

    def test_live_query_counts_mechanics_from_database(self):
        User.objects.create_user(username='manager', password='pass12345', role='manager')
        result = execute_read_query({
            'model': 'mechanics',
            'aggregates': [{'function': 'count', 'field': 'id', 'alias': 'total'}],
            'limit': 1,
        }, 'manager')
        import json
        payload = json.loads(result)
        self.assertEqual(payload['rows'][0]['total'], 2)

    def test_live_query_enforces_mechanic_job_assignment_scope(self):
        assigned = self._create_jobcard(self.mechanic, 'DHA-1001')
        other = self._create_jobcard(self.other_mechanic, 'DHA-1002')
        result = execute_read_query({
            'model': 'jobcards',
            'fields': ['job_number', 'status'],
            'limit': 25,
        }, 'mechanic', self.mechanic)
        import json
        payload = json.loads(result)
        returned_numbers = [row['job_number'] for row in payload['rows']]
        self.assertIn(assigned.job_number, returned_numbers)
        self.assertNotIn(other.job_number, returned_numbers)

    def test_live_query_denies_financial_models_to_receptionist(self):
        result = execute_read_query({'model': 'invoices', 'fields': ['invoice_number']}, 'receptionist')
        self.assertIn('not available to this role', result)

    def test_live_query_schema_hides_finance_from_receptionist(self):
        self.assertNotIn('invoices', queryable_schema('receptionist'))
        self.assertIn('invoices', queryable_schema('manager'))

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

    def test_general_chat_history_excludes_workshop_records(self):
        from chatbot.services import _general_conversation_history

        history = [
            {'role': 'user', 'content': 'Show me low stock parts'},
            {'role': 'assistant', 'content': 'Brake pads: 4 in stock.'},
            {'role': 'user', 'content': 'Have you ever been to BD?'},
            {'role': 'assistant', 'content': 'I have not travelled, but I know about Bangladesh.'},
        ]
        safe_history = _general_conversation_history(history)
        self.assertEqual(len(safe_history), 2)
        self.assertEqual(safe_history[0]['content'], 'Have you ever been to BD?')
        self.assertNotIn('Brake pads: 4 in stock.', str(safe_history))

    def test_general_chat_keeps_previous_general_conversation(self):
        from chatbot.services import _general_conversation_history

        history = [
            {'role': 'user', 'content': 'I have a cow'},
            {'role': 'assistant', 'content': 'What is its name?'},
        ]
        self.assertEqual(_general_conversation_history(history), history)


    def _create_jobcard(self, mechanic, registration):
        customer = Customer.objects.create(
            full_name=f'Customer {registration}',
            phone_number=f'017{registration[-8:]}',
        )
        vehicle = Vehicle.objects.create(
            customer=customer,
            registration_number=registration,
            brand='Toyota',
            model_name='Corolla',
        )
        return JobCard.objects.create(
            customer=customer,
            vehicle=vehicle,
            assigned_mechanic=mechanic,
            complaint=f'Private complaint for {registration}',
            diagnosis=f'Private diagnosis for {registration}',
            work_notes=f'Internal notes for {registration}',
        )

    def test_mechanic_retrieval_only_includes_assigned_jobcards(self):
        assigned = self._create_jobcard(self.mechanic, 'DHA-1234')
        other = self._create_jobcard(self.other_mechanic, 'DHA-5678')

        result = build_retrieval_context('Show repair history', role='mechanic', user=self.mechanic)

        self.assertIn(assigned.job_number, result.context_text)
        self.assertNotIn(other.job_number, result.context_text)
        self.assertNotIn('DHA-5678', result.context_text)

    def test_mechanic_without_user_context_gets_no_jobcard_records(self):
        self._create_jobcard(self.mechanic, 'DHA-1234')

        result = build_retrieval_context('Show repair history', role='mechanic')

        self.assertNotIn('DHA-1234', result.context_text)

    def test_receptionist_jobcard_summary_hides_internal_notes(self):
        jobcard = self._create_jobcard(self.mechanic, 'DHA-9876')

        result = build_retrieval_context(
            f'Summarize {jobcard.job_number}',
            role='receptionist',
        )

        self.assertIn(jobcard.job_number, result.context_text)
        self.assertNotIn('Private complaint', result.context_text)
        self.assertNotIn('Private diagnosis', result.context_text)
        self.assertNotIn('Internal notes', result.context_text)


    def test_receptionist_cannot_search_indexed_jobcard_internal_fields(self):
        KnowledgeDocument.objects.create(
            source_app='jobcards', source_model='JobCard', source_object_id='77',
            title='Indexed job card', content='SECRET-INTERNAL-DIAGNOSIS ESTIMATED-COST-999',
            metadata={'kind': 'jobcard'}, embedding=[], content_hash='f' * 64,
        )

        result = build_retrieval_context('Summarize job card diagnosis', role='receptionist')

        self.assertNotIn('SECRET-INTERNAL-DIAGNOSIS', result.context_text)
        self.assertNotIn('ESTIMATED-COST-999', result.context_text)

    def test_receptionist_cannot_retrieve_estimate_breakdowns(self):
        result = build_retrieval_context('Show estimate details', role='receptionist')
        self.assertIn('Estimate and pricing breakdowns are restricted', result.context_text)

    def test_mechanic_cannot_retrieve_customer_directory(self):
        result = build_retrieval_context('Show customer list', role='mechanic', user=self.mechanic)
        self.assertIn('Customer directory access is restricted', result.context_text)


    def test_mechanic_cannot_search_unassigned_indexed_workshop_records(self):
        KnowledgeDocument.objects.create(
            source_app='jobcards', source_model='JobCard', source_object_id='55',
            title='Hidden repair record', content='SECRET-UNASSIGNED-REPAIR',
            metadata={'kind': 'jobcard'}, embedding=[], content_hash='d' * 64,
        )
        KnowledgeDocument.objects.create(
            source_app='vehicles', source_model='Vehicle', source_object_id='55',
            title='Hidden vehicle', content='SECRET-UNASSIGNED-VEHICLE',
            metadata={'kind': 'vehicle'}, embedding=[], content_hash='e' * 64,
        )

        result = build_retrieval_context(
            'Show repair history',
            role='mechanic',
            user=self.mechanic,
        )

        self.assertNotIn('SECRET-UNASSIGNED-REPAIR', result.context_text)
        self.assertNotIn('SECRET-UNASSIGNED-VEHICLE', result.context_text)

    def test_receptionist_cannot_retrieve_inventory_records(self):
        result = build_retrieval_context('Show low stock parts', role='receptionist')
        self.assertIn('Inventory records are restricted', result.context_text)

    def test_mechanic_cannot_get_billing_context(self):
        result = build_retrieval_context('Show invoice total for customer', role='mechanic')
        self.assertIn('restricted', result.context_text.lower())
