import logging
from bot.client import BinanceClient

logger = logging.getLogger("OrderManager")

class OrderManager:
    def __init__(self, client: BinanceClient):
        self.client = client

    def execute_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
        logger.info(f"Constructing entry payload for {side} {order_type} on {symbol}")
        
        payload = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(quantity),
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("A precise execution price is strictly mandatory for LIMIT orders.")
            payload["price"] = str(price)
            payload["timeInForce"] = "GTC"

        endpoint = "/fapi/v1/order"
        return self.client.send_signed_request("POST", endpoint, payload)