"""Pipeline stage management utilities.

This module provides utilities for managing pipeline stages.
"""

from typing import Any

from django.db.models import QuerySet, Count, Sum
from decimal import Decimal

from crm.pipeline.models import Pipeline, DealStage, Deal


class StageManager:
    """Utility class for managing pipeline stages."""
    
    @staticmethod
    def create_default_stages(pipeline: Pipeline) -> list[DealStage]:
        """Create default stages for a pipeline.
        
        Args:
            pipeline: Pipeline instance.
            
        Returns:
            List of created DealStage instances.
        """
        stages_data = [
            {"name": "Lead", "probability": 10, "order": 1},
            {"name": "Qualified", "probability": 25, "order": 2},
            {"name": "Proposal", "probability": 50, "order": 3},
            {"name": "Negotiation", "probability": 75, "order": 4},
            {"name": "Won", "probability": 100, "order": 5, "is_won": True},
            {"name": "Lost", "probability": 0, "order": 6, "is_lost": True},
        ]
        
        stages = []
        for data in stages_data:
            stage = DealStage.objects.create(pipeline=pipeline, **data)
            stages.append(stage)
        
        return stages
    
    @staticmethod
    def get_stage_metrics(stage: DealStage) -> dict[str, Any]:
        """Get metrics for a stage.
        
        Args:
            stage: DealStage instance.
            
        Returns:
            Dictionary with stage metrics.
        """
        deals = Deal.objects.filter(
            stage=stage, is_deleted=False, is_won=False, is_lost=False
        )
        
        return {
            "deal_count": deals.count(),
            "total_value": deals.aggregate(Sum("value"))["value__sum"] or Decimal("0"),
            "avg_value": deals.aggregate(models.Avg("value"))["value__avg"] or Decimal("0"),
        }
    
    @staticmethod
    def get_pipeline_metrics(pipeline: Pipeline) -> dict[str, Any]:
        """Get overall metrics for a pipeline.
        
        Args:
            pipeline: Pipeline instance.
            
        Returns:
            Dictionary with pipeline metrics.
        """
        deals = Deal.objects.filter(
            pipeline=pipeline, is_deleted=False, is_won=False, is_lost=False
        )
        
        return {
            "total_deals": deals.count(),
            "total_value": deals.aggregate(Sum("value"))["value__sum"] or Decimal("0"),
            "weighted_value": sum(d.weighted_value for d in deals),
            "stages": [
                {
                    "stage": stage,
                    "metrics": StageManager.get_stage_metrics(stage),
                }
                for stage in pipeline.stages.all()
            ],
        }
