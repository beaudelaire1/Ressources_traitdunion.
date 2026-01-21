# CRM Module

A comprehensive Customer Relationship Management module for Django applications with contact management, lead tracking, sales pipeline, and activity logging.

## Features

- **Contact Management**: Manage contacts with detailed information
- **Company Management**: Track organizations and relationships
- **Lead Tracking**: Convert leads through sales funnel
- **Sales Pipeline**: Customizable stages and deal tracking
- **Activity Logging**: Record calls, emails, meetings
- **Task Management**: Assign and track tasks
- **Notes**: Add timestamped notes to contacts

## Installation

1. Add to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    'crm',
    'crm.contacts',
    'crm.pipeline',
]
```

2. Run migrations:

```bash
python manage.py makemigrations crm
python manage.py migrate crm
```

## Quick Start

### Managing Contacts

```python
from crm.contacts.models import Contact

# Create a contact
contact = Contact.objects.create(
    first_name="John",
    last_name="Doe",
    email="john.doe@example.com",
    phone="+1-555-1234",
    company=company,
    title="CTO",
    owner=request.user,
)

# Add tags
contact.tags = "vip, decision-maker"
contact.save()
```

### Managing Leads

```python
from crm.contacts.models import Lead

# Create a lead
lead = Lead.objects.create(
    contact=contact,
    source="website",
    status="new",
    score=75,
    assigned_to=sales_rep,
)

# Convert lead
lead.convert()
```

### Creating Deals

```python
from crm.pipeline.models import Pipeline, DealStage, Deal
from decimal import Decimal

# Create pipeline with stages
pipeline = Pipeline.objects.create(
    name="Standard Sales",
    is_default=True,
)

# Create stages
from crm.pipeline.stages import StageManager
StageManager.create_default_stages(pipeline)

# Create a deal
deal = Deal.objects.create(
    title="Website Redesign - Acme Corp",
    contact=contact,
    company=company,
    pipeline=pipeline,
    stage=pipeline.stages.get(name="Proposal"),
    value=Decimal("15000.00"),
    probability=50,
    expected_close_date=next_month,
    owner=sales_rep,
)

# Mark as won
deal.mark_won()
```

### Logging Activities

```python
from crm.models import Activity

activity = Activity.objects.create(
    activity_type="call",
    title="Follow-up call",
    description="Discussed project timeline and budget",
    activity_date=timezone.now(),
    duration=30,  # minutes
    user=request.user,
    contact=contact,
    outcome="positive",
)
```

### Managing Tasks

```python
from crm.models import Task

task = Task.objects.create(
    title="Send proposal",
    description="Prepare and send project proposal",
    due_date=tomorrow,
    priority="high",
    status="pending",
    assigned_to=user,
    contact=contact,
)

# Check if overdue
if task.is_overdue:
    print("Task is overdue!")
```

## Models Reference

### Contact
- Full contact information (name, email, phone, address)
- Company affiliation
- Social media links (LinkedIn, Twitter)
- Owner assignment
- Tags and notes
- Soft delete support

### Lead
- Associated with a contact
- Source tracking
- Status progression
- Lead scoring (0-100)
- Conversion tracking

### Company
- Organization details
- Industry and size
- Multiple contacts
- Activity history
- Soft delete support

### Deal
- Sales opportunity tracking
- Pipeline and stage management
- Value and probability
- Expected/actual close dates
- Win/loss tracking
- Weighted value calculation

### Activity
- Multiple activity types (call, email, meeting, etc.)
- Duration tracking
- Outcome recording
- Linked to contacts and companies

### Task
- Due date tracking
- Priority levels
- Status management
- User assignment
- Overdue detection

## Views

```python
# urls.py
from django.urls import path
from crm.views import CompanyListView, CompanyDetailView
from crm.contacts.views import ContactListView, ContactDetailView, LeadListView

urlpatterns = [
    # Companies
    path('companies/', CompanyListView.as_view(), name='company_list'),
    path('companies/<int:pk>/', CompanyDetailView.as_view(), name='company_detail'),
    
    # Contacts
    path('contacts/', ContactListView.as_view(), name='contact_list'),
    path('contacts/<int:pk>/', ContactDetailView.as_view(), name='contact_detail'),
    
    # Leads
    path('leads/', LeadListView.as_view(), name='lead_list'),
]
```

## Pipeline Management

### Creating Custom Pipelines

```python
from crm.pipeline.models import Pipeline, DealStage

pipeline = Pipeline.objects.create(
    name="Enterprise Sales",
    description="Sales process for enterprise clients",
)

# Create custom stages
stages = [
    DealStage.objects.create(
        pipeline=pipeline,
        name="Discovery",
        probability=10,
        order=1,
    ),
    DealStage.objects.create(
        pipeline=pipeline,
        name="Proof of Concept",
        probability=30,
        order=2,
    ),
    # ... more stages
]
```

### Pipeline Metrics

```python
from crm.pipeline.stages import StageManager

# Get pipeline metrics
metrics = StageManager.get_pipeline_metrics(pipeline)
print(f"Total deals: {metrics['total_deals']}")
print(f"Total value: ${metrics['total_value']}")
print(f"Weighted value: ${metrics['weighted_value']}")
```

## Admin Interface

The CRM module provides comprehensive Django admin integration for all models with:

- List views with filtering and search
- Inline editing where appropriate
- Related object displays
- Custom actions for bulk operations

## Best Practices

1. **Always assign owners**: Ensure contacts, companies, and deals have owners
2. **Use lead scoring**: Implement consistent scoring criteria (0-100)
3. **Track activities**: Log all customer interactions
4. **Regular pipeline reviews**: Review and update deal stages regularly
5. **Utilize tags**: Use tags for flexible categorization
6. **Set realistic probabilities**: Update deal probabilities as they progress
7. **Clean up regularly**: Archive or delete old, inactive records

## Permissions

The CRM module defines these permissions:

- `crm.add_contact`, `crm.change_contact`, `crm.delete_contact`
- `crm.add_lead`, `crm.change_lead`, `crm.delete_lead`
- `crm.add_company`, `crm.change_company`, `crm.delete_company`
- `crm.add_deal`, `crm.change_deal`, `crm.delete_deal`

## Integration with Other Modules

The CRM module can be extended to integrate with:

- Email marketing systems
- Calendar applications
- Communication tools (phone, video conferencing)
- Analytics dashboards
- Reporting tools

## License

See the main project LICENSE file.
