from metrics.sli import compute_sli, parse_log_line

SAMPLE_LINES = [
    '01/Dec/2026:12:00:00 +0000 200 0.010 127.0.0.1:8000 "GET /api/orders HTTP/1.1"',
    '01/Dec/2026:12:00:01 +0000 200 0.012 127.0.0.1:8000 "GET /api/orders HTTP/1.1"',
    '01/Dec/2026:12:00:02 +0000 500 0.400 127.0.0.1:8001 "GET /api/orders HTTP/1.1"',
    '01/Dec/2026:12:00:03 +0000 200 0.011 127.0.0.1:8000 "GET /api/orders HTTP/1.1"',
    "garbage line that does not match the format",
]


def test_parse_log_line_valid():
    parsed = parse_log_line(SAMPLE_LINES[0])
    assert parsed == {"status": 200, "request_time": 0.010}


def test_parse_log_line_invalid():
    assert parse_log_line("garbage") is None


def test_compute_sli_counts_errors():
    report = compute_sli(SAMPLE_LINES)
    assert report.total_requests == 4
    assert report.error_requests == 1
    assert report.error_rate == 0.25


def test_compute_sli_empty_log():
    report = compute_sli([])
    assert report.total_requests == 0
    assert report.error_rate == 0.0
    assert report.p95_latency_ms == 0.0


def test_compute_sli_p95_latency_is_in_milliseconds():
    report = compute_sli(SAMPLE_LINES)
    # самый медленный запрос в выборке - 0.400с -> 400мс, он и должен быть p95
    # на таком маленьком наборе данных
    assert report.p95_latency_ms == 400.0
