"""Forms for CMS models.

This module provides Django forms for CMS models with validation.
"""

from typing import Any

from django import forms
from django.core.exceptions import ValidationError

from cms.models import Page, Block, Menu, MenuItem


class PageForm(forms.ModelForm):
    """Form for creating and editing pages.
    
    Includes validation for homepage uniqueness and parent relationship.
    
    Example:
        form = PageForm(data=request.POST)
        if form.is_valid():
            page = form.save(commit=False)
            page.author = request.user
            page.save()
    """
    
    class Meta:
        model = Page
        fields = [
            "title",
            "slug",
            "content",
            "excerpt",
            "parent",
            "template",
            "is_published",
            "published_at",
            "is_homepage",
            "allow_comments",
            "meta_title",
            "meta_description",
            "meta_keywords",
        ]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 15, "class": "wysiwyg"}),
            "excerpt": forms.Textarea(attrs={"rows": 3}),
            "meta_description": forms.Textarea(attrs={"rows": 2}),
            "published_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }
    
    def clean_parent(self) -> Page | None:
        """Validate parent relationship to prevent circular references.
        
        Returns:
            Validated parent page or None.
            
        Raises:
            ValidationError: If circular reference detected.
        """
        parent = self.cleaned_data.get("parent")
        if parent and self.instance.pk:
            if parent.pk == self.instance.pk:
                raise ValidationError("A page cannot be its own parent.")
            
            # Check for circular reference
            current = parent
            while current:
                if current.pk == self.instance.pk:
                    raise ValidationError("Circular parent relationship detected.")
                current = current.parent
        
        return parent
    
    def clean(self) -> dict[str, Any]:
        """Validate form data.
        
        Returns:
            Cleaned data dictionary.
            
        Raises:
            ValidationError: If validation fails.
        """
        cleaned_data = super().clean()
        is_homepage = cleaned_data.get("is_homepage")
        
        # Ensure only one homepage exists
        if is_homepage:
            existing_homepage = Page.objects.filter(
                is_homepage=True, is_deleted=False
            ).exclude(pk=self.instance.pk if self.instance.pk else None)
            
            if existing_homepage.exists():
                raise ValidationError(
                    "Another page is already set as homepage. "
                    "Please unpublish it first."
                )
        
        return cleaned_data


class BlockForm(forms.ModelForm):
    """Form for creating and editing content blocks.
    
    Includes validation for identifier uniqueness.
    
    Example:
        form = BlockForm(data=request.POST)
        if form.is_valid():
            block = form.save()
    """
    
    class Meta:
        model = Block
        fields = [
            "title",
            "content",
            "block_type",
            "page",
            "identifier",
            "order",
            "is_active",
        ]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 10, "class": "wysiwyg"}),
        }
    
    def clean_identifier(self) -> str:
        """Validate identifier uniqueness if provided.
        
        Returns:
            Validated identifier string.
            
        Raises:
            ValidationError: If identifier already exists.
        """
        identifier = self.cleaned_data.get("identifier")
        if identifier:
            existing = Block.objects.filter(identifier=identifier).exclude(
                pk=self.instance.pk if self.instance.pk else None
            )
            if existing.exists():
                raise ValidationError(
                    f"A block with identifier '{identifier}' already exists."
                )
        return identifier


class MenuForm(forms.ModelForm):
    """Form for creating and editing menus.
    
    Example:
        form = MenuForm(data=request.POST)
        if form.is_valid():
            menu = form.save()
    """
    
    class Meta:
        model = Menu
        fields = ["name", "slug", "location", "order", "is_active"]


class MenuItemForm(forms.ModelForm):
    """Form for creating and editing menu items.
    
    Includes validation to ensure either URL or page is provided.
    
    Example:
        form = MenuItemForm(data=request.POST)
        if form.is_valid():
            menu_item = form.save()
    """
    
    class Meta:
        model = MenuItem
        fields = [
            "menu",
            "title",
            "url",
            "page",
            "parent",
            "order",
            "is_active",
            "open_in_new_tab",
            "css_class",
        ]
    
    def clean(self) -> dict[str, Any]:
        """Validate that either URL or page is provided.
        
        Returns:
            Cleaned data dictionary.
            
        Raises:
            ValidationError: If neither URL nor page is provided.
        """
        cleaned_data = super().clean()
        url = cleaned_data.get("url")
        page = cleaned_data.get("page")
        parent = cleaned_data.get("parent")
        
        if not url and not page:
            raise ValidationError(
                "Please provide either a URL or select a page to link to."
            )
        
        # Prevent circular parent relationship
        if parent and self.instance.pk:
            if parent.pk == self.instance.pk:
                raise ValidationError("A menu item cannot be its own parent.")
            
            # Check for circular reference
            current = parent
            while current:
                if current.pk == self.instance.pk:
                    raise ValidationError("Circular parent relationship detected.")
                current = current.parent
        
        return cleaned_data
