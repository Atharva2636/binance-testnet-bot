import click

def validate_symbol(ctx, param, value):
    if not value:
        raise click.BadParameter("Symbol cannot be empty.")
    normalized = value.upper().strip()
    if not normalized.endswith("USDT"):
        raise click.BadParameter("Only USDT-M pairs (e.g., BTCUSDT) are allowed for this testnet profile.")
    return normalized

def validate_side(ctx, param, value):
    normalized = value.upper().strip()
    if normalized not in ["BUY", "SELL"]:
        raise click.BadParameter("Side must be either BUY or SELL.")
    return normalized

def validate_order_type(ctx, param, value):
    normalized = value.upper().strip()
    if normalized not in ["MARKET", "LIMIT"]:
        raise click.BadParameter("Order type must be either MARKET or LIMIT.")
    return normalized

def validate_positive_float(ctx, param, value):
    if value is not None and value <= 0:
        raise click.BadParameter("Value must be strictly greater than 0.")
    return value