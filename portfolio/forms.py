from django import forms

from .models import ContactMessage


class ContactMessageForm(forms.ModelForm):
    """Validates visitor contact messages with honeypot spam filtering."""

    website = forms.CharField(required=False, widget=forms.HiddenInput())

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Lalina Eya",
                    "autocomplete": "name",
                    "maxlength": "120",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "you@example.com",
                    "autocomplete": "email",
                    "maxlength": "254",
                }
            ),
            "subject": forms.TextInput(
                attrs={
                    "placeholder": "UI design collaboration, web project, or hello",
                    "maxlength": "160",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "Tell me about your idea, timeline, or question...",
                    "rows": 4,
                    "maxlength": "2500",
                }
            ),
        }

    def clean_name(self) -> str:
        name = self.cleaned_data.get("name", "").strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your name (at least 2 characters).")
        return name

    def clean_message(self) -> str:
        message = self.cleaned_data.get("message", "").strip()
        if len(message) < 10:
            raise forms.ValidationError("Please write a brief message (at least 10 characters).")
        return message

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("website"):
            raise forms.ValidationError("Spam submission detected.")
        return cleaned
