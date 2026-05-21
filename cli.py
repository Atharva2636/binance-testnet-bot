import os
import sys
import click
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceClient
from bot.orders import OrderManager
from bot.validators import validate_symbol, validate_side, validate_order_type, validate_positive_float

load_dotenv()
setup_logging()

@click.command()
@click.option("--symbol", "-s", required=True, callback=validate_symbol, help="Target pair token (e.g. BTCUSDT)")
@click.option("--side", "-d", required=True, callback=validate_side, help="Execution side: BUY or SELL")
@click.option("--type", "-t", "order_type", required=True, callback=validate_order_type, help="Order execution logic: MARKET or LIMIT")
@click.option("--qty", "-q", required=True, type=float, callback=validate_positive_float, help="Volume size allocation")
@click.option("--price", "-p", type=float, callback=validate_positive_float, help="Required validation price for LIMIT configurations only")
def main(symbol, side, order_type, qty, price):
    if order_type == "LIMIT" and price is None:
        raise click.UsageError("Validation Failed: The --price (-p) parameter is mandatory when using LIMIT order types.")

    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        click.secho("Execution Error: Target credentials environment keys BINANCE_API_KEY or BINANCE_API_SECRET are missing.", fg="red", bold=True)
        sys.exit(1)

    click.secho("\n=== ORDER REQUEST SUMMARY ===", fg="cyan", bold=True)
    click.echo(f"Target Symbol: {symbol}")
    click.echo(f"Directional Side: {side}")
    click.echo(f"Order Logic: {order_type}")
    click.echo(f"Volume Units: {qty}")
    if price:
        click.echo(f"Limit Execution Price Target: {price}")
    click.echo("=============================\n")

    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
        manager = OrderManager(client=client)
        
        click.echo("Dispatching transaction stream payload securely to endpoints...")
        response = manager.execute_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty,
            price=price
        )

        click.secho("\n✔ TRANSACTION COMPLETED SUCCESSFULLY", fg="green", bold=True)
        click.echo(f"Order ID Reference: {response.get('orderId')}")
        click.echo(f"Current State Status: {response.get('status')}")
        click.echo(f"Filled Quantities: {response.get('executedQty')}")
        click.echo(f"Execution Weighted Average Price: {response.get('avgPrice', '0.0')}")
        
    except Exception as error:
        click.secho("\n✖ TRANSACTION DISPATCH ATTEMPT FAILED", fg="red", bold=True)
        click.secho(f"Reason: {str(error)}", fg="yellow")
        sys.exit(1)

if __name__ == "__main__":
    main()