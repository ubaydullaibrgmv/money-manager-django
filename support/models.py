from django.conf import settings
from django.db import models


class Conversation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="support_conversations"
    )
    is_resolved = models.BooleanField(default=False, verbose_name="Hal etilgan")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Chat: {self.user.username} (Yopilgan: {self.is_resolved})"

    class Meta:
        verbose_name = "Suhbat"
        verbose_name_plural = "Suhbatlar"


class Message(models.Model):
    SENDER_CHOICES = (
        ("user", "User"),
        ("admin", "Admin"),
    )

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages"
    )
    sender_type = models.CharField(max_length=10, choices=SENDER_CHOICES)
    text = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender_type}: {self.text[:30]}..."

    class Meta:
        ordering = ['created_at']