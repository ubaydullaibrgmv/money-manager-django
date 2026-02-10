from django import forms
from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Xabaringizni yozing...",
                "style": "resize: none; position: relative; z-index: 1000;",
                "id": "chat-message-input"
            })
        }
