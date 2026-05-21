import hmac
import hashlib
import time
import requests
import logging

logger = logging.getLogger("BinanceClient")

class BinanceClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = "https://testnet.binancefuture.com"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _generate_signature(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def send_signed_request(self, method: str, endpoint: str, payload: dict = None) -> dict:
        if payload is None:
            payload = {}
        
        params = payload.copy()
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = 5000

        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        signature = self._generate_signature(query_string)
        full_url = f"{self.base_url}{endpoint}?{query_string}&signature={signature}"

        logger.info(f"Sending {method} request to {endpoint} with payload parameters.")
        
        try:
            response = self.session.request(method, full_url, timeout=10)
            logger.info(f"Received HTTP Status Code: {response.status_code}")
            
            try:
                response_json = response.json()
            except ValueError:
                logger.error("Failed to parse response body as JSON.")
                raise Exception(f"Malformed JSON response from server: {response.text}")

            if response.status_code != 200:
                logger.error(f"Binance API returned error status: {response_json}")
                raise Exception(f"Binance API Error [{response_json.get('code')}]: {response_json.get('msg')}")

            return response_json

        except requests.exceptions.Timeout:
            logger.error("Network request timed out.")
            raise Exception("Network connection timeout while connecting to Binance Futures Testnet.")
        except requests.exceptions.RequestException as e:
            logger.error(f"Network subsystem encountered an error: {str(e)}")
            raise Exception(f"Network transport level failure: {str(e)}")