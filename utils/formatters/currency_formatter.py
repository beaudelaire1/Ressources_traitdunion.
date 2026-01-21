"""Currency formatting utilities.

This module provides utilities for formatting currency values, parsing
currency strings, and converting between currencies.

Example:
    >>> from utils.formatters import format_currency, get_currency_symbol
    >>> 
    >>> format_currency(1234.56, 'USD')
    '$1,234.56'
    >>> get_currency_symbol('EUR')
    '€'
"""

import re
from decimal import Decimal
from typing import Any

from django.utils.translation import gettext as _


# Currency symbols mapping
CURRENCY_SYMBOLS = {
    'USD': '$',
    'EUR': '€',
    'GBP': '£',
    'JPY': '¥',
    'CNY': '¥',
    'INR': '₹',
    'CAD': 'C$',
    'AUD': 'A$',
    'CHF': 'CHF',
    'SEK': 'kr',
    'NZD': 'NZ$',
    'MXN': 'Mex$',
    'BRL': 'R$',
    'ZAR': 'R',
    'RUB': '₽',
    'KRW': '₩',
    'SGD': 'S$',
    'HKD': 'HK$',
    'NOK': 'kr',
    'DKK': 'kr',
    'PLN': 'zł',
    'THB': '฿',
    'IDR': 'Rp',
    'MYR': 'RM',
    'TRY': '₺',
    'AED': 'د.إ',
    'SAR': 'ر.س',
}

# Currencies without decimal places
NO_DECIMAL_CURRENCIES = {
    'JPY', 'KRW', 'VND', 'CLP', 'ISK', 'TWD',
}

# Currency display names
CURRENCY_NAMES = {
    'USD': 'US Dollar',
    'EUR': 'Euro',
    'GBP': 'British Pound',
    'JPY': 'Japanese Yen',
    'CNY': 'Chinese Yuan',
    'INR': 'Indian Rupee',
    'CAD': 'Canadian Dollar',
    'AUD': 'Australian Dollar',
    'CHF': 'Swiss Franc',
    'SEK': 'Swedish Krona',
    'NZD': 'New Zealand Dollar',
    'MXN': 'Mexican Peso',
    'BRL': 'Brazilian Real',
    'ZAR': 'South African Rand',
    'RUB': 'Russian Ruble',
    'KRW': 'South Korean Won',
    'SGD': 'Singapore Dollar',
    'HKD': 'Hong Kong Dollar',
    'NOK': 'Norwegian Krone',
    'DKK': 'Danish Krone',
}


def get_currency_symbol(currency_code: str) -> str:
    """Get currency symbol for a currency code.
    
    Args:
        currency_code: ISO 4217 currency code (e.g., 'USD', 'EUR').
        
    Returns:
        Currency symbol.
        
    Example:
        >>> get_currency_symbol('USD')
        '$'
        >>> get_currency_symbol('EUR')
        '€'
    """
    return CURRENCY_SYMBOLS.get(currency_code.upper(), currency_code.upper())


def format_currency(
    amount: float | Decimal | int,
    currency_code: str = 'USD',
    locale: str = 'en_US',
    symbol_position: str = 'before',
    include_symbol: bool = True,
    decimal_places: int | None = None,
) -> str:
    """Format a number as currency.
    
    Args:
        amount: Amount to format.
        currency_code: ISO 4217 currency code (default: 'USD').
        locale: Locale code (default: 'en_US').
        symbol_position: Position of symbol ('before' or 'after').
        include_symbol: Whether to include currency symbol.
        decimal_places: Number of decimal places (None for auto-detect).
        
    Returns:
        Formatted currency string.
        
    Example:
        >>> format_currency(1234.56, 'USD')
        '$1,234.56'
        >>> format_currency(1234.56, 'EUR', symbol_position='after')
        '1,234.56€'
        >>> format_currency(1234, 'JPY')
        '¥1,234'
    """
    # Convert to Decimal for precision
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    
    currency_code = currency_code.upper()
    
    # Determine decimal places
    if decimal_places is None:
        if currency_code in NO_DECIMAL_CURRENCIES:
            decimal_places = 0
        else:
            decimal_places = 2
    
    # Round to specified decimal places
    amount = amount.quantize(Decimal(10) ** -decimal_places)
    
    # Format the number with thousand separators
    if decimal_places > 0:
        formatted = f"{amount:,.{decimal_places}f}"
    else:
        formatted = f"{int(amount):,}"
    
    # Add currency symbol if requested
    if include_symbol:
        symbol = get_currency_symbol(currency_code)
        
        if symbol_position == 'before':
            formatted = f"{symbol}{formatted}"
        else:
            formatted = f"{formatted}{symbol}"
    
    return formatted


def parse_currency(
    value: str,
    currency_code: str | None = None,
) -> Decimal:
    """Parse a currency string to a Decimal value.
    
    Args:
        value: Currency string to parse (e.g., '$1,234.56').
        currency_code: Optional currency code for validation.
        
    Returns:
        Decimal value.
        
    Raises:
        ValueError: If unable to parse currency string.
        
    Example:
        >>> parse_currency('$1,234.56')
        Decimal('1234.56')
        >>> parse_currency('€1.234,56')
        Decimal('1234.56')
    """
    # Remove currency symbols and whitespace
    cleaned = value.strip()
    
    # Remove known currency symbols
    for symbol in CURRENCY_SYMBOLS.values():
        cleaned = cleaned.replace(symbol, '')
    
    cleaned = cleaned.strip()
    
    # Handle different decimal separators
    # European format: 1.234,56
    # US format: 1,234.56
    
    # Count dots and commas
    dot_count = cleaned.count('.')
    comma_count = cleaned.count(',')
    
    if dot_count == 0 and comma_count == 0:
        # No separators, just digits
        pass
    elif dot_count == 0 and comma_count == 1:
        # Either thousand separator or decimal separator
        parts = cleaned.split(',')
        if len(parts[1]) == 3:
            # Thousand separator
            cleaned = cleaned.replace(',', '')
        else:
            # Decimal separator
            cleaned = cleaned.replace(',', '.')
    elif dot_count == 1 and comma_count == 0:
        # Either thousand separator or decimal separator
        parts = cleaned.split('.')
        if len(parts[1]) == 3:
            # Thousand separator
            cleaned = cleaned.replace('.', '')
        else:
            # Decimal separator (already correct)
            pass
    elif dot_count > 0 and comma_count > 0:
        # Both present, determine which is decimal separator
        last_dot = cleaned.rfind('.')
        last_comma = cleaned.rfind(',')
        
        if last_comma > last_dot:
            # Comma is decimal separator (European)
            cleaned = cleaned.replace('.', '').replace(',', '.')
        else:
            # Dot is decimal separator (US)
            cleaned = cleaned.replace(',', '')
    
    # Remove any remaining non-numeric characters except decimal point and minus
    cleaned = re.sub(r'[^\d.-]', '', cleaned)
    
    try:
        return Decimal(cleaned)
    except (ValueError, ArithmeticError) as e:
        raise ValueError(f"Unable to parse currency string: {value}") from e


def convert_currency(
    amount: float | Decimal,
    from_currency: str,
    to_currency: str,
    exchange_rates: dict[str, float] | None = None,
) -> Decimal:
    """Convert amount from one currency to another.
    
    Note: This is a simple conversion function. For production use with
    real-time rates, integrate with a currency exchange API.
    
    Args:
        amount: Amount to convert.
        from_currency: Source currency code.
        to_currency: Target currency code.
        exchange_rates: Dictionary of exchange rates relative to a base currency.
                       Format: {'USD': 1.0, 'EUR': 0.85, ...}
        
    Returns:
        Converted amount as Decimal.
        
    Raises:
        ValueError: If exchange rates not provided or currencies not found.
        
    Example:
        >>> rates = {'USD': 1.0, 'EUR': 0.85, 'GBP': 0.73}
        >>> convert_currency(100, 'USD', 'EUR', rates)
        Decimal('85.00')
    """
    if not exchange_rates:
        raise ValueError(
            "Exchange rates must be provided. "
            "For production, integrate with a currency exchange API."
        )
    
    from_currency = from_currency.upper()
    to_currency = to_currency.upper()
    
    if from_currency == to_currency:
        return Decimal(str(amount))
    
    if from_currency not in exchange_rates:
        raise ValueError(f"Exchange rate not found for currency: {from_currency}")
    
    if to_currency not in exchange_rates:
        raise ValueError(f"Exchange rate not found for currency: {to_currency}")
    
    # Convert to Decimal
    amount = Decimal(str(amount))
    
    # Convert to base currency, then to target currency
    base_amount = amount / Decimal(str(exchange_rates[from_currency]))
    converted = base_amount * Decimal(str(exchange_rates[to_currency]))
    
    # Round to 2 decimal places unless target is no-decimal currency
    if to_currency in NO_DECIMAL_CURRENCIES:
        return converted.quantize(Decimal('1'))
    else:
        return converted.quantize(Decimal('0.01'))


class CurrencyFormatter:
    """Currency formatter class with configuration.
    
    Provides a convenient way to format currency values with consistent settings.
    
    Example:
        >>> formatter = CurrencyFormatter(currency_code='EUR', symbol_position='after')
        >>> formatter.format(1234.56)
        '1,234.56€'
        >>> formatter.parse('1,234.56€')
        Decimal('1234.56')
    """
    
    def __init__(
        self,
        currency_code: str = 'USD',
        locale: str = 'en_US',
        symbol_position: str = 'before',
        include_symbol: bool = True,
        decimal_places: int | None = None,
    ) -> None:
        """Initialize the currency formatter.
        
        Args:
            currency_code: ISO 4217 currency code.
            locale: Locale code.
            symbol_position: Position of symbol ('before' or 'after').
            include_symbol: Whether to include currency symbol.
            decimal_places: Number of decimal places.
        """
        self.currency_code = currency_code.upper()
        self.locale = locale
        self.symbol_position = symbol_position
        self.include_symbol = include_symbol
        self.decimal_places = decimal_places
    
    def format(self, amount: float | Decimal | int) -> str:
        """Format an amount using configured settings.
        
        Args:
            amount: Amount to format.
            
        Returns:
            Formatted currency string.
        """
        return format_currency(
            amount,
            self.currency_code,
            self.locale,
            self.symbol_position,
            self.include_symbol,
            self.decimal_places,
        )
    
    def parse(self, value: str) -> Decimal:
        """Parse a currency string using configured settings.
        
        Args:
            value: Currency string to parse.
            
        Returns:
            Decimal value.
        """
        return parse_currency(value, self.currency_code)
    
    def get_symbol(self) -> str:
        """Get the currency symbol.
        
        Returns:
            Currency symbol.
        """
        return get_currency_symbol(self.currency_code)
    
    def get_name(self) -> str:
        """Get the currency display name.
        
        Returns:
            Currency name.
        """
        return CURRENCY_NAMES.get(self.currency_code, self.currency_code)
