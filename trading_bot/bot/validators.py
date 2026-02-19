"""Input validation for trading bot."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError


def validate_symbol(symbol: str) -> str:
    """Validate trading symbol format.

    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT).

    Returns:
        Uppercase symbol if valid.

    Raises:
        ValidationError: If symbol is invalid.
    """
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol cannot be empty")
    symbol = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{5,20}$", symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be 5-20 alphanumeric chars (e.g., BTCUSDT)"
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate order side.

    Args:
        side: BUY or SELL.

    Returns:
        Uppercase side if valid.

    Raises:
        ValidationError: If side is invalid.
    """
    if not side or not isinstance(side, str):
        raise ValidationError("Side cannot be empty")
    side = side.strip().upper()
    if side not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side '{side}'. Must be BUY or SELL")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type.

    Args:
        order_type: MARKET or LIMIT.

    Returns:
        Uppercase order type if valid.

    Raises:
        ValidationError: If order type is invalid.
    """
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type cannot be empty")
    order_type = order_type.strip().upper()
    if order_type not in ("MARKET", "LIMIT"):
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be MARKET or LIMIT"
        )
    return order_type


def validate_quantity(quantity: str | float) -> str:
    """Validate order quantity.

    Args:
        quantity: Order quantity as string or number.

    Returns:
        Quantity as string for API.

    Raises:
        ValidationError: If quantity is invalid.
    """
    try:
        qty = Decimal(str(quantity))
    except (InvalidOperation, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Must be a positive number")
    if qty <= 0:
        raise ValidationError("Quantity must be greater than zero")
    # Binance typically accepts up to 8 decimal places
    return str(qty)


def validate_price(price: str | float, required: bool = False) -> str | None:
    """Validate order price (for LIMIT orders).

    Args:
        price: Order price as string or number.
        required: Whether price is mandatory.

    Returns:
        Price as string for API, or None if not required and not provided.

    Raises:
        ValidationError: If price is invalid.
    """
    if price is None or (isinstance(price, str) and not price.strip()):
        if required:
            raise ValidationError("Price is required for LIMIT orders")
        return None
    try:
        p = Decimal(str(price))
    except (InvalidOperation, TypeError):
        raise ValidationError(f"Invalid price '{price}'. Must be a positive number")
    if p <= 0:
        raise ValidationError("Price must be greater than zero")
    return str(p)
