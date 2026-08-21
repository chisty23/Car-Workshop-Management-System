from django.conf import settings
from django.db import models


class ChatHistory(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_history')
    message = models.TextField()
    response = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
        ]

    def __str__(self):
        return f'{self.user} @ {self.created_at:%Y-%m-%d %H:%M}'


class KnowledgeDocument(models.Model):
    source_app = models.CharField(max_length=100, db_index=True)
    source_model = models.CharField(max_length=100, db_index=True)
    source_object_id = models.CharField(max_length=100, db_index=True)
    title = models.CharField(max_length=255)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    embedding = models.JSONField(default=list, blank=True)
    content_hash = models.CharField(max_length=64, db_index=True)
    indexed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-indexed_at']
        constraints = [
            models.UniqueConstraint(fields=['source_app', 'source_model', 'source_object_id'], name='unique_knowledge_source_object'),
        ]
        indexes = [
            models.Index(fields=['source_app', 'source_model']),
            models.Index(fields=['source_model', 'source_object_id']),
        ]

    def __str__(self):
        return f'{self.source_app}.{self.source_model}#{self.source_object_id}: {self.title}'
