"""Події Helpdesk і статистика одного процесу."""

import json
import logging
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from math import ceil


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(
            {
                "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
                "level": record.levelname.lower(),
                "event": record.getMessage(),
                **record.fields,
            }
        )


logger = logging.getLogger("app.events")
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)


def log_event(event: str, level: int = logging.INFO, **fields: object) -> None:
    logger.log(level, event, extra={"fields": fields})


class Metrics:
    def __init__(self) -> None:
        self.codes: Counter[int] = Counter()
        self.durations: deque[float] = deque(maxlen=10_000)

    def record(self, status: int, duration_ms: float) -> None:
        self.codes[status] += 1
        self.durations.append(duration_ms)

    def snapshot(self) -> dict:
        values = sorted(self.durations)
        return {
            "requests_total": self.codes.total(),
            "errors_total": sum(count for code, count in self.codes.items() if code >= 500),
            "status_codes": dict(self.codes),
            "duration_ms_p95": values[ceil(len(values) * 0.95) - 1] if values else 0,
        }
