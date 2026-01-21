"""Pipeline and deal models for CRM.

This module provides models for managing sales pipelines and deals.
"""

from decimal import Decimal
from typing import Any

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.models.base import TimeStampedModel, SoftDeleteModel
from core.models.mixins import OrderableMixin


class Pipeline(TimeStampedModel, SoftDeleteModel):
    """Sales pipeline model.
    
    Represents a sales pipeline with customizable stages.
    
    Attributes:
        name: Pipeline name.
        description: Pipeline description.
        is_default: Whether this is the default pipeline.
        is_active: Active status.
    
    Example:
        pipeline = Pipeline.objects.create(
            name="Standard Sales",
            description="Our standard sales process",
            is_default=True,
        )
    """
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Pipeline name",
    )
    description = models.TextField(
        blank=True,
        help_text="Pipeline description",
    )
    is_default = models.BooleanField(
        default=False,
        help_text="Is this the default pipeline?",
    )
    is_active = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Is this pipeline active?",
    )
    
    class Meta:
        verbose_name = "Pipeline"
        verbose_name_plural = "Pipelines"
        ordering = ["-is_default", "name"]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.name
    
    def save(self, *args, **kwargs) -> None:
        """Save pipeline, ensuring only one default."""
        if self.is_default:
            Pipeline.objects.exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class DealStage(TimeStampedModel, OrderableMixin):
    """Stage in a sales pipeline.
    
    Represents a stage in the sales process with win probability.
    
    Attributes:
        pipeline: Associated pipeline.
        name: Stage name.
        probability: Win probability percentage (0-100).
        is_won: Whether this stage represents a won deal.
        is_lost: Whether this stage represents a lost deal.
    
    Example:
        stage = DealStage.objects.create(
            pipeline=pipeline,
            name="Proposal",
            probability=50,
            order=3,
        )
    """
    
    pipeline = models.ForeignKey(
        Pipeline,
        on_delete=models.CASCADE,
        related_name="stages",
        help_text="Associated pipeline",
    )
    name = models.CharField(
        max_length=100,
        help_text="Stage name",
    )
    probability = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Win probability percentage (0-100)",
    )
    is_won = models.BooleanField(
        default=False,
        help_text="Does this stage represent a won deal?",
    )
    is_lost = models.BooleanField(
        default=False,
        help_text="Does this stage represent a lost deal?",
    )
    
    class Meta:
        verbose_name = "Deal Stage"
        verbose_name_plural = "Deal Stages"
        ordering = ["pipeline", "order"]
        unique_together = [["pipeline", "name"]]
        indexes = [
            models.Index(fields=["pipeline", "order"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return f"{self.pipeline.name} - {self.name}"


class Deal(TimeStampedModel, SoftDeleteModel):
    """Deal/Opportunity model.
    
    Represents a sales opportunity with value and stage tracking.
    
    Attributes:
        title: Deal title.
        contact: Associated contact.
        company: Associated company.
        pipeline: Sales pipeline.
        stage: Current stage in pipeline.
        value: Deal value.
        currency: Currency code.
        probability: Win probability (0-100).
        expected_close_date: Expected closing date.
        actual_close_date: Actual closing date.
        owner: User responsible for this deal.
        notes: Additional notes.
        is_won: Deal was won.
        is_lost: Deal was lost.
        lost_reason: Reason for losing deal.
    
    Example:
        deal = Deal.objects.create(
            title="Website Redesign - Acme Corp",
            contact=contact,
            company=company,
            pipeline=pipeline,
            stage=proposal_stage,
            value=Decimal("15000.00"),
            expected_close_date=next_month,
            owner=sales_rep,
        )
    """
    
    CURRENCY_CHOICES = [
        ("USD", "US Dollar"),
        ("EUR", "Euro"),
        ("GBP", "British Pound"),
        ("CAD", "Canadian Dollar"),
    ]
    
    title = models.CharField(
        max_length=255,
        db_index=True,
        help_text="Deal title",
    )
    contact = models.ForeignKey(
        "crm.Contact",
        on_delete=models.CASCADE,
        related_name="deals",
        help_text="Primary contact",
    )
    company = models.ForeignKey(
        "crm.Company",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deals",
        help_text="Associated company",
    )
    pipeline = models.ForeignKey(
        Pipeline,
        on_delete=models.PROTECT,
        related_name="deals",
        help_text="Sales pipeline",
    )
    stage = models.ForeignKey(
        DealStage,
        on_delete=models.PROTECT,
        related_name="deals",
        help_text="Current stage",
    )
    value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Deal value",
    )
    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default="USD",
        help_text="Currency",
    )
    probability = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Win probability (0-100)",
    )
    expected_close_date = models.DateField(
        db_index=True,
        help_text="Expected closing date",
    )
    actual_close_date = models.DateField(
        null=True,
        blank=True,
        help_text="Actual closing date",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="owned_deals",
        help_text="User responsible for this deal",
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes",
    )
    is_won = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Was this deal won?",
    )
    is_lost = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Was this deal lost?",
    )
    lost_reason = models.TextField(
        blank=True,
        help_text="Reason for losing deal",
    )
    
    class Meta:
        verbose_name = "Deal"
        verbose_name_plural = "Deals"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["pipeline", "stage"]),
            models.Index(fields=["owner", "-created_at"]),
            models.Index(fields=["expected_close_date"]),
            models.Index(fields=["is_won", "is_lost"]),
        ]
    
    def __str__(self) -> str:
        """Return string representation."""
        return self.title
    
    def get_absolute_url(self) -> str:
        """Get URL for this deal."""
        return reverse("crm:deal_detail", kwargs={"pk": self.pk})
    
    @property
    def weighted_value(self) -> Decimal:
        """Calculate weighted value based on probability."""
        return self.value * Decimal(self.probability / 100)
    
    @property
    def is_overdue(self) -> bool:
        """Check if deal is past expected close date."""
        if self.is_won or self.is_lost:
            return False
        return self.expected_close_date < timezone.now().date()
    
    def mark_won(self, close_date: Any = None) -> None:
        """Mark deal as won."""
        self.is_won = True
        self.is_lost = False
        self.actual_close_date = close_date or timezone.now().date()
        self.probability = 100
        self.save()
    
    def mark_lost(self, reason: str = "", close_date: Any = None) -> None:
        """Mark deal as lost."""
        self.is_won = False
        self.is_lost = True
        self.lost_reason = reason
        self.actual_close_date = close_date or timezone.now().date()
        self.probability = 0
        self.save()
