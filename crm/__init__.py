"""Customer Relationship Management (CRM) module.

This module provides a complete CRM solution for managing contacts, leads,
opportunities, and sales pipelines.

Features:
    - Contact and lead management
    - Sales pipeline with stages
    - Deal tracking
    - Activity logging
    - Task management
    - Communication history

Example:
    from crm.models import Contact, Lead, Deal
    
    # Create a contact
    contact = Contact.objects.create(
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        company="Acme Corp",
    )
    
    # Create a lead
    lead = Lead.objects.create(
        contact=contact,
        source="website",
        status="new",
    )
    
    # Create a deal
    deal = Deal.objects.create(
        title="Website Redesign",
        contact=contact,
        value=5000.00,
        stage="proposal",
    )
"""

default_app_config = "crm.apps.CRMConfig"

__version__ = "1.0.0"
