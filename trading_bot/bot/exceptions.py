"""Custom exceptions for the trading bot."""

from __future__ import annotations


class TradingBotError(Exception):
    """Base exception for trading bot."""

    pass


class ValidationError(TradingBotError):
    """Raised when user input validation fails."""

    pass


class APIError(TradingBotError):
    """Raised when Binance API returns an error."""

    def __init__(self, message: str, code: int | None = None, response: dict | None = None):
        super().__init__(message)
        self.code = code
        self.response = response or {}


class NetworkError(TradingBotError):
    """Raised when network/connection fails."""

    pass
