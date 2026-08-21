from django.contrib import admin

from .models import ChatHistory, KnowledgeDocument


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'message_preview')
    list_filter = ('created_at', 'user')
    search_fields = ('message', 'response', 'user__username', 'user__email')
    readonly_fields = ('created_at',)

    def message_preview(self, obj):
        return obj.message[:80]

    message_preview.short_description = 'Message'


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ('source_app', 'source_model', 'source_object_id', 'title', 'indexed_at')
    list_filter = ('source_app', 'source_model', 'indexed_at')
    search_fields = ('title', 'content', 'source_object_id')
    readonly_fields = ('indexed_at', 'content_hash')
