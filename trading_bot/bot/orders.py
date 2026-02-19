"""Order placement logic."""

from __future__ import annotations

from .client import BinanceFuturesClient
from .exceptions import APIError, NetworkError, ValidationError
from .validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)
from .logging_config import setup_logging

logger = setup_logging()


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str | float,
    price: str | float | None = None,
) -> dict:
    """Place a validated order via the client.

    Args:
        client: Initialized Binance Futures client.
        symbol: Trading pair (e.g., BTCUSDT).
        side: BUY or SELL.
        order_type: MARKET or LIMIT.
        quantity: Order quantity.
        price: Limit price (required for LIMIT orders).

    Returns:
        Order response from API.

    Raises:
        ValidationError: If input validation fails.
        APIError: If API returns an error.
        NetworkError: If network request fails.
    """
    # Validate inputs
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, required=(order_type == "LIMIT"))

    # Build order summary
    order_summary = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "price": price,
    }
    logger.info("Order request: %s", order_summary)

    # Place order
    response = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )

    return response


def format_order_response(response: dict) -> str:
    """Format order response for display.

    Args:
        response: Raw API response.

    Returns:
        Human-readable formatted string.
    """
    lines = [
        "--- Order Response ---",
        f"Order ID:      {response.get('orderId', 'N/A')}",
        f"Client Order:  {response.get('clientOrderId', 'N/A')}",
        f"Status:        {response.get('status', 'N/A')}",
        f"Symbol:        {response.get('symbol', 'N/A')}",
        f"Side:          {response.get('side', 'N/A')}",
        f"Type:          {response.get('type', 'N/A')}",
        f"Orig Qty:      {response.get('origQty', 'N/A')}",
        f"Executed Qty:  {response.get('executedQty', '0')}",
        f"Avg Price:     {response.get('avgPrice', '0') or 'N/A'}",
    ]
    if "cumQuote" in response and response.get("cumQuote"):
        lines.append(f"Cum Quote:     {response.get('cumQuote', 'N/A')}")
    return "\n".join(lines)
