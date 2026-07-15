import argparse
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Any

from bot.client import BinanceFuturesTestnetClient
from bot.exceptions import BinanceAPIError, NetworkError, ValidationError
from bot.logging_config import configure_logging
from bot.orders import OrderRequest, place_order
from bot.validators import validate_inputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument(
        "--order-type",
        required=True,
        choices=["MARKET", "LIMIT"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Limit price (required for LIMIT)")
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_TESTNET_API_KEY"),
        help="Binance testnet API key (or BINANCE_TESTNET_API_KEY env var)",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_TESTNET_API_SECRET"),
        help="Binance testnet API secret (or BINANCE_TESTNET_API_SECRET env var)",
    )
    parser.add_argument(
        "--log-file",
        default="logs/app.log",
        help="Path to log file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print payload without sending to Binance",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Print a realistic simulated response (clearly marked, no API call)",
    )
    return parser


def print_order_summary(order: OrderRequest) -> None:
    print("\nOrder Request Summary")
    print("---------------------")
    print(f"Symbol     : {order.symbol}")
    print(f"Side       : {order.side}")
    print(f"Order Type : {order.order_type}")
    print(f"Quantity   : {order.quantity}")
    print(f"Price      : {order.price if order.price is not None else '-'}")


def print_order_response(response: dict[str, Any]) -> None:
    avg_price = response.get("avgPrice") or response.get("price")
    print("\nOrder Response Details")
    print("----------------------")
    print(f"orderId     : {response.get('orderId', '-')}")
    print(f"status      : {response.get('status', '-')}")
    print(f"executedQty : {response.get('executedQty', '-')}")
    print(f"avgPrice    : {avg_price if avg_price is not None else '-'}")


def build_simulated_response(order: OrderRequest) -> dict[str, Any]:
    now_id = int(datetime.now(timezone.utc).timestamp())
    if order.order_type == "MARKET":
        return {
            "orderId": now_id,
            "status": "FILLED",
            "executedQty": str(order.quantity),
            "avgPrice": "64250.10",
            "symbol": order.symbol,
            "side": order.side,
            "type": order.order_type,
        }

    return {
        "orderId": now_id,
        "status": "NEW",
        "executedQty": "0",
        "avgPrice": "0.00",
        "symbol": order.symbol,
        "side": order.side,
        "type": order.order_type,
        "price": str(order.price),
    }


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    configure_logging(args.log_file)
    logger = logging.getLogger("cli")

    try:
        validated = validate_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        if validated["order_type"] == "LIMIT" and validated["price"] is None:
            raise ValidationError("price is required when order_type is LIMIT")

        order = OrderRequest(
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
        )

        print_order_summary(order)

        if args.dry_run:
            logger.info("Dry run mode enabled. No API request sent.")
            print("\nSUCCESS: Dry run completed (no order sent).")
            return 0

        if args.simulate:
            logger.info("Simulation mode enabled. No API request sent.")
            response = build_simulated_response(order)
            print("\nSIMULATED OUTPUT")
            print("----------------")
            print_order_response(response)
            print("\nSUCCESS: Simulated order completed (no real order sent).")
            return 0

        if not args.api_key or not args.api_secret:
            raise ValidationError(
                "API credentials missing. Provide --api-key/--api-secret or set env vars "
                "BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET."
            )

        client = BinanceFuturesTestnetClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
        )
        response = place_order(client, order)
        print_order_response(response)
        print("\nSUCCESS: Order placed on Binance Futures Testnet.")
        return 0

    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\nFAILURE: Validation error: {exc}")
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"\nFAILURE: Binance API error: {exc}")
        return 3
    except NetworkError as exc:
        logger.error("Network error: %s", exc)
        print(f"\nFAILURE: Network error: {exc}")
        return 4
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unexpected error")
        print(f"\nFAILURE: Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
