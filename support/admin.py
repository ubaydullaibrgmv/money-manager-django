from django.contrib import admin
from .models import Conversation, Message

class MessageInline(admin.TabularInline):
    model = Message
    extra = 1
    readonly_fields = ('created_at',)
    fields = ('sender_type', 'text', 'created_at')

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_resolved', 'created_at', 'updated_at')
    list_filter = ('is_resolved',)
    search_fields = ('user__username',)
    inlines = [MessageInline]

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for instance in instances:
            if isinstance(instance, Message) and not instance.pk:
                instance.sender_type = 'admin'
            instance.save()
        formset.save_m2m()