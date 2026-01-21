"""Forms for contact and lead management.

This module provides Django forms for CRM contacts and leads.
"""

from typing import Any

from django import forms
from django.core.exceptions import ValidationError

from crm.contacts.models import Contact, Lead, ContactNote


class ContactForm(forms.ModelForm):
    """Form for creating and editing contacts."""
    
    class Meta:
        model = Contact
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "mobile",
            "title",
            "company",
            "department",
            "address",
            "city",
            "state",
            "postal_code",
            "country",
            "linkedin_url",
            "twitter_handle",
            "tags",
            "notes",
            "is_active",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
            "address": forms.Textarea(attrs={"rows": 2}),
        }
    
    def clean_email(self) -> str:
        """Validate email uniqueness."""
        email = self.cleaned_data.get("email")
        if email:
            existing = Contact.objects.filter(email=email, is_deleted=False).exclude(
                pk=self.instance.pk if self.instance.pk else None
            )
            if existing.exists():
                raise ValidationError(
                    f"A contact with email '{email}' already exists."
                )
        return email


class LeadForm(forms.ModelForm):
    """Form for creating and editing leads."""
    
    class Meta:
        model = Lead
        fields = [
            "contact",
            "source",
            "status",
            "score",
            "assigned_to",
            "notes",
        ]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 4}),
            "score": forms.NumberInput(attrs={"min": 0, "max": 100}),
        }
    
    def clean_score(self) -> int:
        """Validate score is between 0 and 100."""
        score = self.cleaned_data.get("score", 0)
        if score < 0 or score > 100:
            raise ValidationError("Lead score must be between 0 and 100.")
        return score


class ContactNoteForm(forms.ModelForm):
    """Form for creating contact notes."""
    
    class Meta:
        model = ContactNote
        fields = ["note", "is_pinned"]
        widgets = {
            "note": forms.Textarea(attrs={"rows": 3, "placeholder": "Add a note..."}),
        }
