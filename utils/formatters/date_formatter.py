"""Date and time formatting utilities.

This module provides utilities for formatting dates, times, and datetimes
in various formats, including relative time representations.

Example:
    >>> from utils.formatters import format_date, format_relative_time
    >>> from datetime import datetime, timedelta
    >>> 
    >>> now = datetime.now()
    >>> format_date(now, 'long')
    'January 15, 2024'
    >>> 
    >>> past = now - timedelta(hours=2)
    >>> format_relative_time(past)
    '2 hours ago'
"""

from datetime import datetime, date, time, timedelta, timezone
from typing import Literal
from zoneinfo import ZoneInfo

from django.utils import timezone as django_timezone
from django.utils.translation import gettext as _
from django.utils.translation import ngettext


DateFormatType = Literal['short', 'medium', 'long', 'full', 'iso']
TimeFormatType = Literal['short', 'medium', 'long', 'full']


def format_date(
    value: date | datetime,
    format_type: DateFormatType = 'medium',
    locale: str = 'en',
) -> str:
    """Format a date in various formats.
    
    Args:
        value: Date or datetime object to format.
        format_type: Format type ('short', 'medium', 'long', 'full', 'iso').
        locale: Locale code (default: 'en').
        
    Returns:
        Formatted date string.
        
    Example:
        >>> from datetime import date
        >>> d = date(2024, 1, 15)
        >>> format_date(d, 'short')
        '01/15/2024'
        >>> format_date(d, 'long')
        'January 15, 2024'
    """
    if isinstance(value, datetime):
        value = value.date()
    
    formats = {
        'short': '%m/%d/%Y',
        'medium': '%b %d, %Y',
        'long': '%B %d, %Y',
        'full': '%A, %B %d, %Y',
        'iso': '%Y-%m-%d',
    }
    
    format_string = formats.get(format_type, formats['medium'])
    return value.strftime(format_string)


def format_datetime(
    value: datetime,
    format_type: DateFormatType = 'medium',
    time_format: TimeFormatType = 'short',
    timezone_name: str | None = None,
    locale: str = 'en',
) -> str:
    """Format a datetime in various formats.
    
    Args:
        value: Datetime object to format.
        format_type: Date format type.
        time_format: Time format type.
        timezone_name: Timezone name (e.g., 'America/New_York'). If None, uses current timezone.
        locale: Locale code (default: 'en').
        
    Returns:
        Formatted datetime string.
        
    Example:
        >>> from datetime import datetime
        >>> dt = datetime(2024, 1, 15, 14, 30, 45)
        >>> format_datetime(dt, 'medium', 'short')
        'Jan 15, 2024, 2:30 PM'
    """
    # Convert to specified timezone if provided
    if timezone_name:
        if value.tzinfo is None:
            value = django_timezone.make_aware(value)
        value = value.astimezone(ZoneInfo(timezone_name))
    elif value.tzinfo is None:
        value = django_timezone.make_aware(value)
    
    date_str = format_date(value, format_type, locale)
    time_str = format_time(value, time_format)
    
    return f"{date_str}, {time_str}"


def format_time(
    value: time | datetime,
    format_type: TimeFormatType = 'short',
) -> str:
    """Format a time in various formats.
    
    Args:
        value: Time or datetime object to format.
        format_type: Format type ('short', 'medium', 'long', 'full').
        
    Returns:
        Formatted time string.
        
    Example:
        >>> from datetime import time
        >>> t = time(14, 30, 45)
        >>> format_time(t, 'short')
        '2:30 PM'
        >>> format_time(t, 'medium')
        '2:30:45 PM'
    """
    if isinstance(value, datetime):
        value = value.time()
    
    formats = {
        'short': '%I:%M %p',
        'medium': '%I:%M:%S %p',
        'long': '%I:%M:%S %p %Z',
        'full': '%I:%M:%S %p %Z',
    }
    
    format_string = formats.get(format_type, formats['short'])
    
    # Create a datetime object for strftime (time objects have limited strftime support)
    dt = datetime.combine(date.today(), value)
    return dt.strftime(format_string)


def format_relative_time(
    value: datetime,
    reference: datetime | None = None,
    locale: str = 'en',
) -> str:
    """Format a datetime as relative time (e.g., 'in 3 hours', '2 days ago').
    
    Args:
        value: Datetime to format.
        reference: Reference datetime (default: now).
        locale: Locale code (default: 'en').
        
    Returns:
        Relative time string.
        
    Example:
        >>> from datetime import datetime, timedelta
        >>> now = datetime.now()
        >>> past = now - timedelta(hours=2)
        >>> format_relative_time(past)
        '2 hours ago'
        >>> future = now + timedelta(days=3)
        >>> format_relative_time(future)
        'in 3 days'
    """
    if reference is None:
        reference = django_timezone.now()
    
    # Ensure both datetimes are timezone-aware
    if value.tzinfo is None:
        value = django_timezone.make_aware(value)
    if reference.tzinfo is None:
        reference = django_timezone.make_aware(reference)
    
    delta = value - reference
    is_future = delta.total_seconds() > 0
    
    # Get absolute delta
    delta = abs(delta)
    seconds = int(delta.total_seconds())
    
    if seconds < 60:
        unit = ngettext('second', 'seconds', seconds)
        count = seconds
    elif seconds < 3600:
        count = seconds // 60
        unit = ngettext('minute', 'minutes', count)
    elif seconds < 86400:
        count = seconds // 3600
        unit = ngettext('hour', 'hours', count)
    elif seconds < 604800:
        count = seconds // 86400
        unit = ngettext('day', 'days', count)
    elif seconds < 2592000:  # ~30 days
        count = seconds // 604800
        unit = ngettext('week', 'weeks', count)
    elif seconds < 31536000:  # ~365 days
        count = seconds // 2592000
        unit = ngettext('month', 'months', count)
    else:
        count = seconds // 31536000
        unit = ngettext('year', 'years', count)
    
    if is_future:
        return _('in {count} {unit}').format(count=count, unit=unit)
    else:
        return _('{count} {unit} ago').format(count=count, unit=unit)


def format_time_ago(
    value: datetime,
    locale: str = 'en',
) -> str:
    """Format a datetime as 'time ago' (always past tense).
    
    Similar to format_relative_time but assumes the datetime is in the past
    and uses more natural language.
    
    Args:
        value: Datetime to format.
        locale: Locale code (default: 'en').
        
    Returns:
        Time ago string.
        
    Example:
        >>> from datetime import datetime, timedelta
        >>> now = datetime.now()
        >>> past = now - timedelta(seconds=30)
        >>> format_time_ago(past)
        'just now'
        >>> past = now - timedelta(hours=5)
        >>> format_time_ago(past)
        '5 hours ago'
    """
    now = django_timezone.now()
    
    if value.tzinfo is None:
        value = django_timezone.make_aware(value)
    
    delta = now - value
    seconds = int(delta.total_seconds())
    
    if seconds < 0:
        return _('just now')
    elif seconds < 60:
        return _('just now')
    elif seconds < 120:
        return _('a minute ago')
    elif seconds < 3600:
        minutes = seconds // 60
        return ngettext(
            '{count} minute ago',
            '{count} minutes ago',
            minutes
        ).format(count=minutes)
    elif seconds < 7200:
        return _('an hour ago')
    elif seconds < 86400:
        hours = seconds // 3600
        return ngettext(
            '{count} hour ago',
            '{count} hours ago',
            hours
        ).format(count=hours)
    elif seconds < 172800:
        return _('yesterday')
    elif seconds < 604800:
        days = seconds // 86400
        return ngettext(
            '{count} day ago',
            '{count} days ago',
            days
        ).format(count=days)
    elif seconds < 1209600:
        return _('a week ago')
    elif seconds < 2592000:
        weeks = seconds // 604800
        return ngettext(
            '{count} week ago',
            '{count} weeks ago',
            weeks
        ).format(count=weeks)
    elif seconds < 5184000:
        return _('a month ago')
    elif seconds < 31536000:
        months = seconds // 2592000
        return ngettext(
            '{count} month ago',
            '{count} months ago',
            months
        ).format(count=months)
    elif seconds < 63072000:
        return _('a year ago')
    else:
        years = seconds // 31536000
        return ngettext(
            '{count} year ago',
            '{count} years ago',
            years
        ).format(count=years)


def parse_date(
    value: str,
    format_string: str | None = None,
) -> date:
    """Parse a date string into a date object.
    
    Args:
        value: Date string to parse.
        format_string: Format string (default: tries common formats).
        
    Returns:
        Parsed date object.
        
    Raises:
        ValueError: If unable to parse the date string.
        
    Example:
        >>> parse_date('2024-01-15')
        datetime.date(2024, 1, 15)
        >>> parse_date('01/15/2024', '%m/%d/%Y')
        datetime.date(2024, 1, 15)
    """
    if format_string:
        return datetime.strptime(value, format_string).date()
    
    # Try common formats
    common_formats = [
        '%Y-%m-%d',  # ISO format
        '%m/%d/%Y',  # US format
        '%d/%m/%Y',  # European format
        '%Y/%m/%d',  # Alternative ISO
        '%b %d, %Y',  # Medium format
        '%B %d, %Y',  # Long format
    ]
    
    for fmt in common_formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    
    raise ValueError(f"Unable to parse date string: {value}")


class DateFormatter:
    """Date formatter class with configuration.
    
    Provides a convenient way to format dates with consistent settings.
    
    Example:
        >>> formatter = DateFormatter(format_type='long', timezone_name='America/New_York')
        >>> formatter.format(datetime.now())
        'January 15, 2024, 2:30 PM EST'
    """
    
    def __init__(
        self,
        format_type: DateFormatType = 'medium',
        time_format: TimeFormatType = 'short',
        timezone_name: str | None = None,
        locale: str = 'en',
    ) -> None:
        """Initialize the date formatter.
        
        Args:
            format_type: Date format type.
            time_format: Time format type.
            timezone_name: Timezone name.
            locale: Locale code.
        """
        self.format_type = format_type
        self.time_format = time_format
        self.timezone_name = timezone_name
        self.locale = locale
    
    def format(self, value: datetime) -> str:
        """Format a datetime using configured settings.
        
        Args:
            value: Datetime to format.
            
        Returns:
            Formatted datetime string.
        """
        return format_datetime(
            value,
            self.format_type,
            self.time_format,
            self.timezone_name,
            self.locale,
        )
    
    def format_date(self, value: date | datetime) -> str:
        """Format a date using configured settings.
        
        Args:
            value: Date to format.
            
        Returns:
            Formatted date string.
        """
        return format_date(value, self.format_type, self.locale)
    
    def format_relative(self, value: datetime, reference: datetime | None = None) -> str:
        """Format a datetime as relative time.
        
        Args:
            value: Datetime to format.
            reference: Reference datetime.
            
        Returns:
            Relative time string.
        """
        return format_relative_time(value, reference, self.locale)
