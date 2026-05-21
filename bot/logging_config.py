import logging
import os

def setup_logging():
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler("bot.log", mode="a"),
            logging.StreamHandler()
        ]
    )
    # Silence third-party network noise
    logging.getLogger("urllib3").setLevel(logging.WARNING)