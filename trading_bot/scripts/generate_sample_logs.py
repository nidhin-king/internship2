#!/usr/bin/env python3
"""Generate sample log files for MARKET and LIMIT orders (for submission).

Run this script to create example log files in logs/ directory.
For real logs, run the actual bot with your API credentials:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bot.logging_config import setup_logging


def main():
    log_dir = Path(__file__).resolve().parent.parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    # Create separate sample log files
    for order_type, log_name in [("MARKET", "sample_MARKET_order.log"), ("LIMIT", "sample_LIMIT_order.log")]:
        log_file = log_dir / log_name
        logger = logging.getLogger(f"sample_{order_type}")
        logger.handlers.clear()
        logger.setLevel(logging.DEBUG)
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        logger.addHandler(handler)

        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        logger.info(
            "Order request: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': '%s', 'quantity': '0.001', 'price': %s}",
            order_type,
            "50000" if order_type == "LIMIT" else "None",
        )
        logger.info(
            "API Request: POST /fapi/v1/order | params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': '%s', "
            "'quantity': '0.001', 'newOrderRespType': 'RESULT', 'timestamp': ...}",
            order_type,
        )
        if order_type == "LIMIT":
            logger.info(
                "API Request params (cont.): price=50000, timeInForce=GTC"
            )
        logger.info(
            "API Response: status=200, body={'orderId': 12345678, 'symbol': 'BTCUSDT', 'status': '%s', "
            "'executedQty': '0.001', 'avgPrice': '97500.50', ...}",
            "FILLED" if order_type == "MARKET" else "NEW",
        )
        logger.info("%s order completed successfully", order_type)

        print(f"Created: {log_file}")


if __name__ == "__main__":
    main()
