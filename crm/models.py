"""Core CRM models for contacts, companies, and activities.

This module provides the foundational CRM models for managing business
relationships and interactions.
"""

from typing import Any
from decimal import Decimal

from django.conf import settings
from django.core.validators import EmailValidator, RegexValidator
from django.db import models
from django.urls import reverse

from core.models.base import TimeStampedModel, SoftDeleteModel
from core.models.mixins import ActivatableMixin


class Company(TimeStampedModel, SoftDeleteModel):
    """Company/Organization model.
    
    Represents a business entity in the CRM system.
    
    Attributes:
        name: Company name.
        website: Company website URL.
        industry: Industry/sector.
        size: Company size category.
        phone: Primary phone number.
        address: Street address.
        city: City.
        state: State/province.
        postal_code: Postal/ZIP code.
        country: Country.
        notes: Additional notes.
        owner: User responsible for this company.
    
    Example:
        company = Company.objects.create(
            name="Acme Corp",
            website="https://acme.com",
            industry="technology",
            size="51-200",
        )
    """
    
    SIZE_CHOICES = [
        ("1-10", "1-10 employees"),
        ("11-50", "11-50 employees"),
        ("51-200", "51-200 employees"),
        ("201-500", "201-500 employees"),
        ("501-1000", "501-1000 employees"),
        ("1000+", "1000+ employees"),
    ]
    
    name = models.CharField(
        max_length=255,
        db_index=True,
        help_text="Company name",
    )
    website = models.URLField(
        blank=True,
        help_text="Company website",
    )
    industry = models.CharField(
        max_length=100,
        blank=True,
        db_index=True,
        help_text="Industry or sector",
    )
    size = models.CharField(
        max_length=20,
        choices=SIZE_CHOICES,
        blank=True,
        help_text="Company size",
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="Primary phone number",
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
    notes = models.TextField(
        blank=True,
        help_text="Additional notes",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="owned_companies",
        help_text="User responsible for this company",
    )
    
    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companies"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name", "is_deleted"]),
            models.Index(fields=["industry"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.name
    
    def get_absolute_url(self) -> str:
        """Get URL for this company.
        
        Returns:
            URL string for company detail view.
        """
        return reverse("crm:company_detail", kwargs={"pk": self.pk})
    
    @property
    def contact_count(self) -> int:
        """Get number of contacts at this company.
        
        Returns:
            Number of active contacts.
        """
        return self.contacts.filter(is_deleted=False).count()


class Activity(TimeStampedModel):
    """Activity log for tracking interactions.
    
    Records all interactions and activities with contacts and companies.
    
    Attributes:
        activity_type: Type of activity (call, email, meeting, etc.).
        title: Activity title.
        description: Detailed description.
        activity_date: Date/time of activity.
        duration: Duration in minutes.
        outcome: Result of the activity.
        user: User who logged this activity.
        contact: Related contact.
        company: Related company.
    
    Example:
        activity = Activity.objects.create(
            activity_type="call",
            title="Follow-up call",
            description="Discussed project requirements",
            activity_date=timezone.now(),
            duration=30,
            user=request.user,
            contact=contact,
        )
    """
    
    ACTIVITY_TYPES = [
        ("call", "Phone Call"),
        ("email", "Email"),
        ("meeting", "Meeting"),
        ("task", "Task"),
        ("note", "Note"),
        ("demo", "Demo"),
        ("other", "Other"),
    ]
    
    activity_type = models.CharField(
        max_length=20,
        choices=ACTIVITY_TYPES,
        db_index=True,
        help_text="Type of activity",
    )
    title = models.CharField(
        max_length=255,
        help_text="Activity title",
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description",
    )
    activity_date = models.DateTimeField(
        db_index=True,
        help_text="Date and time of activity",
    )
    duration = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Duration in minutes",
    )
    outcome = models.CharField(
        max_length=100,
        blank=True,
        help_text="Result or outcome",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activities",
        help_text="User who logged this activity",
    )
    contact = models.ForeignKey(
        "crm.Contact",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="activities",
        help_text="Related contact",
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="activities",
        help_text="Related company",
    )
    
    class Meta:
        verbose_name = "Activity"
        verbose_name_plural = "Activities"
        ordering = ["-activity_date"]
        indexes = [
            models.Index(fields=["activity_type", "-activity_date"]),
            models.Index(fields=["contact", "-activity_date"]),
            models.Index(fields=["company", "-activity_date"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.get_activity_type_display()} - {self.title}"


class Task(TimeStampedModel, ActivatableMixin):
    """Task model for tracking to-do items.
    
    Manages tasks related to contacts, companies, and deals.
    
    Attributes:
        title: Task title.
        description: Task description.
        due_date: Due date.
        priority: Task priority (low, medium, high).
        status: Task status (pending, in_progress, completed).
        assigned_to: User assigned to this task.
        contact: Related contact.
        company: Related company.
        is_completed: Completion status.
        completed_at: Completion date.
    
    Example:
        task = Task.objects.create(
            title="Send proposal",
            description="Prepare and send project proposal",
            due_date=tomorrow,
            priority="high",
            assigned_to=user,
            contact=contact,
        )
    """
    
    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("urgent", "Urgent"),
    ]
    
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    
    title = models.CharField(
        max_length=255,
        help_text="Task title",
    )
    description = models.TextField(
        blank=True,
        help_text="Task description",
    )
    due_date = models.DateTimeField(
        db_index=True,
        help_text="Due date and time",
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="medium",
        db_index=True,
        help_text="Task priority",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        db_index=True,
        help_text="Task status",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assigned_tasks",
        help_text="User assigned to this task",
    )
    contact = models.ForeignKey(
        "crm.Contact",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="tasks",
        help_text="Related contact",
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="tasks",
        help_text="Related company",
    )
    is_completed = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Is this task completed?",
    )
    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Completion date",
    )
    
    class Meta:
        verbose_name = "Task"
        verbose_name_plural = "Tasks"
        ordering = ["due_date", "-priority"]
        indexes = [
            models.Index(fields=["assigned_to", "is_completed", "due_date"]),
            models.Index(fields=["status", "priority"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.title
    
    @property
    def is_overdue(self) -> bool:
        """Check if task is overdue.
        
        Returns:
            True if task is past due and not completed.
        """
        from django.utils import timezone
        return not self.is_completed and self.due_date < timezone.now()
