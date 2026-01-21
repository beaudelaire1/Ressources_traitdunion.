"""Content Management System (CMS) module.

This module provides a complete CMS solution for Django applications with
support for dynamic pages, content blocks, menus, and media management.

Features:
    - Dynamic page management with versioning
    - Flexible content blocks
    - Menu management
    - Media library with gallery support
    - SEO optimization
    - Template system

Example:
    from cms.models import Page, Block
    
    # Create a new page
    page = Page.objects.create(
        title="About Us",
        content="<p>Welcome to our company...</p>",
        is_published=True,
    )
    
    # Add content blocks
    block = Block.objects.create(
        page=page,
        title="Mission Statement",
        content="<p>Our mission is...</p>",
        block_type="text",
    )
"""

default_app_config = "cms.apps.CMSConfig"

__version__ = "1.0.0"
