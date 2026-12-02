"""Разбор лога nginx и подсчёт наблюдаемых SLI: доля ошибок (5xx) и задержка (p95).

Строка лога:
01/Dec/2026:12:34:56 +0000 200 0.012 127.0.0.1:8000 "GET /api/orders HTTP/1.1"
                           ^status ^request_time(сек)  ^upstream_addr   ^request
"""
import re
from dataclasses import dataclass

LOG_LINE_RE = re.compile(
    r"^(?P<time>\S+ \S+) (?P<status>\d+) (?P<request_time>\S+) "
    r"(?P<upstream>\S+) \"(?P<request>[^\"]*)\"$"
)


@dataclass
class SliReport:
    total_requests: int
    error_requests: int
    error_rate: float
    p95_latency_ms: float

    def as_text(self) -> str:
        return (
            f"запросов: {self.total_requests}, "
            f"ошибок (5xx): {self.error_requests}, "
            f"error rate: {self.error_rate:.2%}, "
            f"p95 latency: {self.p95_latency_ms:.0f} мс"
        )


def parse_log_line(line):
    match = LOG_LINE_RE.match(line.strip())
    if not match:
        return None
    status = int(match.group("status"))
    request_time_raw = match.group("request_time")
    try:
        request_time = float(request_time_raw)
    except ValueError:
        return None
    return {"status": status, "request_time": request_time}


def compute_sli(lines) -> SliReport:
    statuses = []
    latencies = []
    for line in lines:
        parsed = parse_log_line(line)
        if parsed is None:
            continue
        statuses.append(parsed["status"])
        latencies.append(parsed["request_time"])

    total = len(statuses)
    if total == 0:
        return SliReport(0, 0, 0.0, 0.0)

    errors = sum(1 for s in statuses if s >= 500)
    error_rate = errors / total

    sorted_latencies = sorted(latencies)
    p95_index = max(0, round(0.95 * (len(sorted_latencies) - 1)))
    p95_latency_ms = sorted_latencies[p95_index] * 1000

    return SliReport(total, errors, error_rate, p95_latency_ms)
