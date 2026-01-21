"""Contact and lead models for CRM.

This module provides models for managing contacts and leads in the CRM system.
"""

from typing import Any

from django.conf import settings
from django.core.validators import EmailValidator
from django.db import models
from django.urls import reverse

from core.models.base import TimeStampedModel, SoftDeleteModel
from core.models.mixins import ActivatableMixin


class ContactManager(models.Manager):
    """Custom manager for Contact model."""
    
    def active(self) -> models.QuerySet["Contact"]:
        """Get active, non-deleted contacts.
        
        Returns:
            QuerySet of active contacts.
        """
        return self.filter(is_active=True, is_deleted=False)
    
    def by_company(self, company) -> models.QuerySet["Contact"]:
        """Get contacts for a specific company.
        
        Args:
            company: Company instance.
            
        Returns:
            QuerySet of contacts for the company.
        """
        return self.active().filter(company=company)


class Contact(TimeStampedModel, ActivatableMixin, SoftDeleteModel):
    """Contact model for managing individual contacts.
    
    Represents a person in the CRM system with contact information
    and relationship tracking.
    
    Attributes:
        first_name: Contact's first name.
        last_name: Contact's last name.
        email: Primary email address.
        phone: Primary phone number.
        mobile: Mobile phone number.
        title: Job title.
        company: Associated company.
        department: Department.
        address: Street address.
        city: City.
        state: State/province.
        postal_code: Postal/ZIP code.
        country: Country.
        linkedin_url: LinkedIn profile URL.
        twitter_handle: Twitter handle.
        notes: Additional notes.
        owner: User responsible for this contact.
        tags: Comma-separated tags.
    
    Example:
        contact = Contact.objects.create(
            first_name="John",
            last_name="Doe",
            email="john.doe@example.com",
            phone="+1-555-1234",
            company=company,
            owner=request.user,
        )
    """
    
    first_name = models.CharField(
        max_length=100,
        db_index=True,
        help_text="First name",
    )
    last_name = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Last name",
    )
    email = models.EmailField(
        unique=True,
        validators=[EmailValidator()],
        help_text="Primary email address",
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="Primary phone number",
    )
    mobile = models.CharField(
        max_length=20,
        blank=True,
        help_text="Mobile phone number",
    )
    title = models.CharField(
        max_length=100,
        blank=True,
        help_text="Job title",
    )
    company = models.ForeignKey(
        "crm.Company",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contacts",
        help_text="Associated company",
    )
    department = models.CharField(
        max_length=100,
        blank=True,
        help_text="Department",
    )
    address = models.CharField(
        max_length=255,
        blank=True,
        help_text="Street address",
    )
    city = models.CharField(
        max_length=100,
        blank=True,
        help_text="City",
    )
    state = models.CharField(
        max_length=100,
        blank=True,
        help_text="State or province",
    )
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Postal or ZIP code",
    )
    country = models.CharField(
        max_length=100,
        blank=True,
        default="USA",
        help_text="Country",
    )
    linkedin_url = models.URLField(
        blank=True,
        help_text="LinkedIn profile URL",
    )
    twitter_handle = models.CharField(
        max_length=50,
        blank=True,
        help_text="Twitter handle (without @)",
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="owned_contacts",
        help_text="User responsible for this contact",
    )
    tags = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated tags",
    )
    
    objects = ContactManager()
    
    class Meta:
        verbose_name = "Contact"
        verbose_name_plural = "Contacts"
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["email"]),
            models.Index(fields=["company", "is_active"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.full_name
    
    @property
    def full_name(self) -> str:
        """Get full name.
        
        Returns:
            Full name string.
        """
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_absolute_url(self) -> str:
        """Get URL for this contact.
        
        Returns:
            URL string for contact detail view.
        """
        return reverse("crm:contact_detail", kwargs={"pk": self.pk})
    
    def get_tags_list(self) -> list[str]:
        """Get tags as a list.
        
        Returns:
            List of tags.
        """
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(",")]


class Lead(TimeStampedModel, SoftDeleteModel):
    """Lead model for tracking potential customers.
    
    Represents a potential customer in various stages of the sales process.
    
    Attributes:
        contact: Associated contact.
        source: How the lead was acquired.
        status: Current lead status.
        score: Lead score (0-100).
        notes: Additional notes.
        assigned_to: User assigned to this lead.
        converted: Whether lead has been converted.
        converted_date: Date of conversion.
    
    Example:
        lead = Lead.objects.create(
            contact=contact,
            source="website",
            status="new",
            score=75,
            assigned_to=sales_rep,
        )
    """
    
    SOURCE_CHOICES = [
        ("website", "Website"),
        ("referral", "Referral"),
        ("advertisement", "Advertisement"),
        ("social_media", "Social Media"),
        ("cold_call", "Cold Call"),
        ("trade_show", "Trade Show"),
        ("partner", "Partner"),
        ("other", "Other"),
    ]
    
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("qualified", "Qualified"),
        ("proposal", "Proposal Sent"),
        ("negotiation", "Negotiation"),
        ("won", "Won"),
        ("lost", "Lost"),
    ]
    
    contact = models.OneToOneField(
        Contact,
        on_delete=models.CASCADE,
        related_name="lead",
        help_text="Associated contact",
    )
    source = models.CharField(
        max_length=50,
        choices=SOURCE_CHOICES,
        db_index=True,
        help_text="Lead source",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new",
        db_index=True,
        help_text="Lead status",
    )
    score = models.IntegerField(
        default=0,
        help_text="Lead score (0-100)",
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="assigned_leads",
        help_text="User assigned to this lead",
    )
    converted = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Has this lead been converted?",
    )
    converted_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date of conversion",
    )
    
    class Meta:
        verbose_name = "Lead"
        verbose_name_plural = "Leads"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["source", "status"]),
            models.Index(fields=["assigned_to", "status"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"Lead: {self.contact.full_name}"
    
    def convert(self) -> None:
        """Mark lead as converted.
        
        Sets the converted flag and records the conversion date.
        """
        from django.utils import timezone
        self.converted = True
        self.converted_date = timezone.now()
        self.status = "won"
        self.save()


class ContactNote(TimeStampedModel):
    """Notes attached to contacts.
    
    Provides a way to add timestamped notes to contacts.
    
    Attributes:
        contact: Associated contact.
        note: Note content.
        created_by: User who created the note.
        is_pinned: Pin important notes to top.
    
    Example:
        note = ContactNote.objects.create(
            contact=contact,
            note="Interested in premium plan",
            created_by=request.user,
            is_pinned=True,
        )
    """
    
    contact = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
        related_name="notes",
        help_text="Associated contact",
    )
    note = models.TextField(
        help_text="Note content",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="contact_notes",
        help_text="User who created this note",
    )
    is_pinned = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Pin this note to the top",
    )
    
    class Meta:
        verbose_name = "Contact Note"
        verbose_name_plural = "Contact Notes"
        ordering = ["-is_pinned", "-created_at"]
        indexes = [
            models.Index(fields=["contact", "-is_pinned", "-created_at"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"Note for {self.contact.full_name} by {self.created_by.username}"
