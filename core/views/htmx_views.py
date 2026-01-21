"""HTMX-ready generic views.

This module provides Django generic views that are optimized for HTMX,
automatically handling partial template rendering and HTMX-specific features.
"""

from typing import Any

from django.contrib import messages
from django.http import HttpResponse
from django.views.generic import CreateView, DeleteView, FormView, ListView, UpdateView

from core.mixins.htmx_mixin import HTMXResponseMixin


class HTMXListView(HTMXResponseMixin, ListView):
    """ListView with built-in HTMX support.
    
    Automatically uses a partial template for HTMX requests,
    perfect for infinite scroll and dynamic list updates.
    
    Attributes:
        htmx_template_name: Template for HTMX requests.
        paginate_by: Number of items per page.
    
    Example:
        class ArticleListView(HTMXListView):
            model = Article
            template_name = "articles/list.html"
            htmx_template_name = "articles/list_partial.html"
            paginate_by = 10
            
        # Template (articles/list.html):
        <div id="article-list">
            {% include "articles/list_partial.html" %}
        </div>
        <div hx-get="?page=2" hx-trigger="revealed" hx-swap="afterend">
            Loading...
        </div>
    """

    paginate_by: int = 20

    def get_context_data(self, **kwargs) -> dict[str, Any]:
        """Add HTMX-specific context data.
        
        Args:
            **kwargs: Additional context variables.
            
        Returns:
            Context dictionary with HTMX flags.
        """
        context = super().get_context_data(**kwargs)
        context["is_htmx"] = self.is_htmx()
        return context


class HTMXCreateView(HTMXResponseMixin, CreateView):
    """CreateView with built-in HTMX support.
    
    Returns a partial template for HTMX requests and can trigger
    client-side events on successful creation.
    
    Attributes:
        htmx_template_name: Template for HTMX requests.
        success_message: Message to display on success.
        htmx_trigger_event: Event to trigger on success.
    
    Example:
        class ArticleCreateView(HTMXCreateView):
            model = Article
            form_class = ArticleForm
            template_name = "articles/form.html"
            htmx_template_name = "articles/form_partial.html"
            success_message = "Article created successfully!"
            htmx_trigger_event = "articleCreated"
            
        # Client-side:
        document.body.addEventListener('articleCreated', (event) => {
            // Refresh article list
        });
    """

    success_message: str = "Object created successfully"
    htmx_trigger_event: str | None = None

    def form_valid(self, form) -> HttpResponse:
        """Handle valid form submission with HTMX support.
        
        Args:
            form: The validated form instance.
            
        Returns:
            HttpResponse with appropriate HTMX headers.
        """
        response = super().form_valid(form)
        
        if self.success_message:
            messages.success(self.request, self.success_message)
            
        return response

    def add_htmx_headers(self, response: HttpResponse) -> None:
        """Add HTMX-specific headers to the response.
        
        Args:
            response: The HttpResponse object to modify.
        """
        super().add_htmx_headers(response)
        
        # Trigger custom event if specified
        if self.htmx_trigger_event:
            response["HX-Trigger"] = self.htmx_trigger_event
            
        # Optionally redirect after creation
        if hasattr(self, "object") and self.object:
            success_url = self.get_success_url()
            if success_url and self.is_htmx():
                response["HX-Redirect"] = success_url


class HTMXUpdateView(HTMXResponseMixin, UpdateView):
    """UpdateView with built-in HTMX support.
    
    Returns a partial template for HTMX requests and handles
    in-place updates seamlessly.
    
    Attributes:
        htmx_template_name: Template for HTMX requests.
        success_message: Message to display on success.
        htmx_trigger_event: Event to trigger on success.
    
    Example:
        class ArticleUpdateView(HTMXUpdateView):
            model = Article
            form_class = ArticleForm
            template_name = "articles/form.html"
            htmx_template_name = "articles/form_partial.html"
            success_message = "Article updated successfully!"
            
        # In-place editing:
        <div hx-get="{% url 'article-update' article.pk %}"
             hx-target="this"
             hx-swap="outerHTML">
            {{ article.title }}
        </div>
    """

    success_message: str = "Object updated successfully"
    htmx_trigger_event: str | None = None

    def form_valid(self, form) -> HttpResponse:
        """Handle valid form submission with HTMX support.
        
        Args:
            form: The validated form instance.
            
        Returns:
            HttpResponse with appropriate HTMX headers.
        """
        response = super().form_valid(form)
        
        if self.success_message:
            messages.success(self.request, self.success_message)
            
        return response

    def add_htmx_headers(self, response: HttpResponse) -> None:
        """Add HTMX-specific headers to the response.
        
        Args:
            response: The HttpResponse object to modify.
        """
        super().add_htmx_headers(response)
        
        if self.htmx_trigger_event:
            response["HX-Trigger"] = self.htmx_trigger_event


class HTMXDeleteView(HTMXResponseMixin, DeleteView):
    """DeleteView with built-in HTMX support.
    
    Returns an empty response or triggers a client-side event
    for HTMX requests, allowing seamless deletion without page reload.
    
    Attributes:
        htmx_template_name: Template for HTMX confirmation dialog.
        success_message: Message to display on success.
        htmx_trigger_event: Event to trigger on success.
    
    Example:
        class ArticleDeleteView(HTMXDeleteView):
            model = Article
            success_message = "Article deleted successfully!"
            htmx_trigger_event = "articleDeleted"
            
        # Client-side:
        <button hx-delete="{% url 'article-delete' article.pk %}"
                hx-target="closest .article-item"
                hx-swap="outerHTML swap:1s"
                hx-confirm="Are you sure?">
            Delete
        </button>
    """

    success_message: str = "Object deleted successfully"
    htmx_trigger_event: str | None = None

    def delete(self, request, *args, **kwargs) -> HttpResponse:
        """Handle object deletion with HTMX support.
        
        Args:
            request: The HTTP request.
            *args: Variable length argument list.
            **kwargs: Arbitrary keyword arguments.
            
        Returns:
            HttpResponse, empty for HTMX requests.
        """
        response = super().delete(request, *args, **kwargs)
        
        if self.success_message:
            messages.success(self.request, self.success_message)
        
        # For HTMX, return empty response (element will be removed)
        if self.is_htmx():
            response = HttpResponse("")
            if self.htmx_trigger_event:
                response["HX-Trigger"] = self.htmx_trigger_event
                
        return response


class HTMXFormView(HTMXResponseMixin, FormView):
    """FormView with built-in HTMX support.
    
    Generic form view with HTMX support for handling
    forms without a specific model.
    
    Attributes:
        htmx_template_name: Template for HTMX requests.
        success_message: Message to display on success.
        htmx_trigger_event: Event to trigger on success.
    
    Example:
        class ContactFormView(HTMXFormView):
            form_class = ContactForm
            template_name = "contact/form.html"
            htmx_template_name = "contact/form_partial.html"
            success_url = reverse_lazy('contact-success')
            success_message = "Message sent successfully!"
            
            def form_valid(self, form):
                # Send email
                form.send_email()
                return super().form_valid(form)
    """

    success_message: str = "Form submitted successfully"
    htmx_trigger_event: str | None = None

    def form_valid(self, form) -> HttpResponse:
        """Handle valid form submission with HTMX support.
        
        Args:
            form: The validated form instance.
            
        Returns:
            HttpResponse with appropriate HTMX headers.
        """
        response = super().form_valid(form)
        
        if self.success_message:
            messages.success(self.request, self.success_message)
            
        return response

    def add_htmx_headers(self, response: HttpResponse) -> None:
        """Add HTMX-specific headers to the response.
        
        Args:
            response: The HttpResponse object to modify.
        """
        super().add_htmx_headers(response)
        
        if self.htmx_trigger_event:
            response["HX-Trigger"] = self.htmx_trigger_event
            
        # Optionally redirect after submission
        if self.is_htmx() and hasattr(self, "get_success_url"):
            try:
                success_url = self.get_success_url()
                if success_url:
                    response["HX-Redirect"] = success_url
            except Exception:
                pass
