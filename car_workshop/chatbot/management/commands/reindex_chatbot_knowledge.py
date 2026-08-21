from django.core.management.base import BaseCommand

from chatbot.knowledge import rebuild_knowledge_base


class Command(BaseCommand):
    help = 'Rebuild the chatbot knowledge index from all existing workshop records.'

    def handle(self, *args, **options):
        counts = rebuild_knowledge_base()
        for name, count in counts.items():
            self.stdout.write(f'{name}: {count}')
        self.stdout.write(self.style.SUCCESS('Chatbot knowledge index rebuilt successfully.'))