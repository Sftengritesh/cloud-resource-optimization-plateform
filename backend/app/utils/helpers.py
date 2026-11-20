"""
Helper utility functions for formatting and mathematical rounding.
"""

def format_currency(value: float) -> str:
    """Formats float value as currency string ($X.XX)."""
    return f"${value:,.2f}"

def format_percentage(value: float) -> str:
    """Formats float value as percentage (X.X%)."""
    return f"{value:.1f}%"
