"""Binance Futures Testnet API client."""

from __future__ import annotations

import hashlib
import hmac
import time
import urllib.parse
from typing import Any

import requests

from .exceptions import APIError, NetworkError
from .logging_config import setup_logging

logger = setup_logging()
BINANCE_FUTURES_TESTNET = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """Client for Binance Futures Testnet (USDT-M) API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str | None = None):
        """Initialize the client.

        Args:
            api_key: Binance API key.
            api_secret: Binance API secret.
            base_url: Base URL for API (default: testnet).
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = (base_url or BINANCE_FUTURES_TESTNET).rstrip("/")

    def _sign(self, params: dict[str, Any]) -> str:
        """Generate HMAC SHA256 signature for request.

        Args:
            params: Query parameters.

        Returns:
            Signature string.
        """
        query_string = urllib.parse.urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        signed: bool = True,
    ) -> dict:
        """Make an HTTP request to the API.

        Args:
            method: HTTP method (GET, POST, etc.).
            endpoint: API endpoint (e.g., /fapi/v1/order).
            params: Request parameters.
            signed: Whether to sign the request.

        Returns:
            JSON response as dict.

        Raises:
            NetworkError: On connection/timeout errors.
            APIError: On API error responses.
        """
        params = params or {}
        url = f"{self.base_url}{endpoint}"

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = 60000  # 60s window for clock drift
            params["signature"] = self._sign(params)

        headers = {"X-MBX-APIKEY": self.api_key}

        try:
            logger.info(
                "API Request: %s %s | params: %s",
                method,
                endpoint,
                {k: v for k, v in params.items() if k != "signature"},
            )
            response = requests.request(
                method=method,
                url=url,
                params=params if method == "GET" else None,
                data=params if method in ("POST", "PUT", "DELETE") else None,
                headers=headers,
                timeout=30,
            )
            logger.info("API Response: status=%s, body=%s", response.status_code, response.text[:500])

        except requests.exceptions.Timeout as e:
            logger.error("API request timeout: %s", e)
            raise NetworkError("Request timed out. Check your connection.") from e
        except requests.exceptions.ConnectionError as e:
            logger.error("API connection error: %s", e)
            raise NetworkError("Connection failed. Check your network.") from e
        except requests.exceptions.RequestException as e:
            logger.error("API request error: %s", e)
            raise NetworkError(f"Request failed: {e}") from e

        try:
            data = response.json()
        except ValueError:
            logger.error("Invalid JSON response: %s", response.text[:200])
            if response.status_code >= 400:
                raise APIError(f"Invalid response from server: {response.text[:200]}")
            raise APIError("Invalid response format from server")

        if response.status_code >= 400:
            error_msg = data.get("msg", response.text)
            error_code = data.get("code")
            logger.error("API error: code=%s, msg=%s", error_code, error_msg)
            raise APIError(error_msg, code=error_code, response=data)

        return data

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
        new_order_resp_type: str = "RESULT",
    ) -> dict:
        """Place an order on Binance Futures.

        Args:
            symbol: Trading pair (e.g., BTCUSDT).
            side: BUY or SELL.
            order_type: MARKET or LIMIT.
            quantity: Order quantity.
            price: Limit price (required for LIMIT orders).
            time_in_force: GTC, IOC, or FOK (for LIMIT).
            new_order_resp_type: ACK, RESULT, or FULL.

        Returns:
            Order response from API.
        """
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": new_order_resp_type,
        }

        if order_type == "MARKET":
            # Market order: quantity only
            pass
        elif order_type == "LIMIT":
            if not price:
                raise ValueError("Price is required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = time_in_force
        else:
            raise ValueError(f"Unsupported order type: {order_type}")

        return self._request("POST", "/fapi/v1/order", params=params)
