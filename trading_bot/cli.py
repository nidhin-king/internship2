#!/usr/bin/env python3
"""CLI entry point for the Binance Futures Testnet trading bot."""

import argparse
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

# Load .env file if present (before importing bot modules)
try:
    from dotenv import load_dotenv
    load_dotenv(project_root / ".env")
except ImportError:
    pass  # python-dotenv optional

from bot.client import BinanceFuturesClient
from bot.exceptions import APIError, NetworkError, ValidationError
from bot.logging_config import setup_logging
from bot.orders import format_order_response, place_order

logger = setup_logging()


def get_env_credentials() -> tuple[str, str]:
    """Load API credentials from environment variables.

    Returns:
        Tuple of (api_key, api_secret).

    Raises:
        SystemExit: If credentials are not set.
    """
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")
    if not api_key or not api_secret:
        logger.error(
            "API credentials not found. Set BINANCE_API_KEY and BINANCE_API_SECRET:\n"
            "  Option 1: Create a .env file in the project root with:\n"
            "    BINANCE_API_KEY=your_key\n"
            "    BINANCE_API_SECRET=your_secret\n"
            "  Option 2: Environment variables (PowerShell): $env:BINANCE_API_KEY='key'; $env:BINANCE_API_SECRET='secret'"
        )
        sys.exit(1)
    return api_key, api_secret


def main() -> None:
    """Run the CLI."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot - Place MARKET and LIMIT orders",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market buy 0.001 BTC
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit sell 0.001 BTC at $50000
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000

Environment:
  BINANCE_API_KEY     API key from https://testnet.binancefuture.com
  BINANCE_API_SECRET  API secret
        """,
    )
    parser.add_argument(
        "--symbol",
        "-s",
        required=True,
        help="Trading pair (e.g., BTCUSDT)",
    )
    parser.add_argument(
        "--side",
        choices=["BUY", "SELL"],
        required=True,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type",
        "-t",
        dest="order_type",
        choices=["MARKET", "LIMIT"],
        required=True,
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity",
        "-q",
        required=True,
        help="Order quantity",
    )
    parser.add_argument(
        "--price",
        "-p",
        default=None,
        help="Limit price (required for LIMIT orders)",
    )

    args = parser.parse_args()

    # Validate price for LIMIT orders
    if args.order_type == "LIMIT" and not args.price:
        logger.error("Error: --price is required for LIMIT orders")
        sys.exit(1)

    # Load credentials
    api_key, api_secret = get_env_credentials()

    # Print order summary
    print("\n" + "=" * 50)
    print("ORDER REQUEST SUMMARY")
    print("=" * 50)
    print(f"  Symbol:   {args.symbol}")
    print(f"  Side:     {args.side}")
    print(f"  Type:     {args.order_type}")
    print(f"  Quantity: {args.quantity}")
    if args.price:
        print(f"  Price:    {args.price}")
    print("=" * 50 + "\n")

    try:
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        response = place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        # Print success and response
        print("\n[OK] SUCCESS - Order placed successfully\n")
        print(format_order_response(response))
        print()

    except ValidationError as e:
        logger.error("Validation error: %s", e)
        sys.exit(1)
    except APIError as e:
        logger.error("API error: %s", e)
        if e.code:
            logger.error("Error code: %s", e.code)
        sys.exit(1)
    except NetworkError as e:
        logger.error("Network error: %s", e)
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
