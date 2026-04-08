import os
import random
import time
from datetime import datetime, timezone

import requests

LOKI_URL = os.getenv("LOKI_URL", "http://localhost:3100/loki/api/v1/push")
APP_NAME = os.getenv("LOKI_APP_NAME", "my_app")
SERVICE_NAME = os.getenv("LOKI_SERVICE_NAME", "crypto-backend")


def send_log_to_loki(message: str, level: str = "INFO", app: str = APP_NAME, service: str = SERVICE_NAME) -> bool:
    """Отправляет лог напрямую в Loki через POST на /loki/api/v1/push."""
    timestamp_ns = str(int(time.time() * 1_000_000_000))
    payload = {
        "streams": [
            {
                "stream": {
                    "app": app,
                    "service": service,
                    "level": level,
                },
                "values": [
                    [timestamp_ns, message]
                ],
            }
        ]
    }

    response = requests.post(LOKI_URL, json=payload, timeout=5)
    response.raise_for_status()
    return response.status_code == 204


class CryptoBackendEmulator:
    def __init__(self) -> None:
        self.prices = {
            "BTC": 68000.0,
            "ETH": 3400.0,
            "SOL": 150.0,
            "DOGE": 0.18,
        }
        self.users = ["alice", "bob", "charlie", "diana"]

    def update_prices(self) -> None:
        for symbol, price in list(self.prices.items()):
            delta = random.uniform(-0.04, 0.04)
            self.prices[symbol] = round(price * (1 + delta), 4)

    def emit_market_log(self) -> None:
        symbol = random.choice(list(self.prices.keys()))
        price = self.prices[symbol]
        send_log_to_loki(
            message=f"market_update symbol={symbol} price={price}",
            level="INFO",
        )

    def emit_trade_log(self) -> None:
        user = random.choice(self.users)
        symbol = random.choice(list(self.prices.keys()))
        side = random.choice(["buy", "sell"])
        amount = round(random.uniform(0.01, 2.5), 4)
        status = random.choices(["success", "warning", "error"], weights=[7, 2, 1])[0]
        level = {"success": "INFO", "warning": "WARNING", "error": "ERROR"}[status]
        send_log_to_loki(
            message=(
                f"trade_event user={user} side={side} symbol={symbol} "
                f"amount={amount} status={status}"
            ),
            level=level,
        )

    def emit_system_log(self) -> None:
        event = random.choice([
            "wallet_sync_completed",
            "risk_check_passed",
            "portfolio_recalculated",
            "background_job_started",
            "api_rate_limit_warning",
        ])
        level = "WARNING" if "warning" in event else "INFO"
        send_log_to_loki(message=f"system_event event={event}", level=level)

    def run(self) -> None:
        send_log_to_loki(
            message=f"emulator_started at={datetime.now(timezone.utc).isoformat()}",
            level="INFO",
        )
        while True:
            self.update_prices()
            random.choice([
                self.emit_market_log,
                self.emit_trade_log,
                self.emit_system_log,
            ])()
            time.sleep(random.uniform(1.5, 4.0))


if __name__ == "__main__":
    print(f"Отправка логов в Loki: {LOKI_URL}")
    print("Для остановки нажмите Ctrl+C")
    emulator = CryptoBackendEmulator()
    try:
        emulator.run()
    except KeyboardInterrupt:
        send_log_to_loki(
            message=f"emulator_stopped at={datetime.now(timezone.utc).isoformat()}",
            level="INFO",
        )
        print("Эмулятор остановлен")
