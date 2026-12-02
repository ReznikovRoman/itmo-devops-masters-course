import pytest

from metrics.error_budget import (
    allowed_downtime_minutes,
    decide,
    remaining_budget_minutes,
)


def test_allowed_downtime_minutes_995_slo_30_days():
    # 99.5% за 30 дней = 0.5% от 43200 минут = 216 минут
    assert allowed_downtime_minutes(0.995, 30) == pytest.approx(216.0)


def test_allowed_downtime_minutes_rejects_bad_slo():
    with pytest.raises(ValueError):
        allowed_downtime_minutes(1.5, 30)


def test_remaining_budget_without_new_observation():
    remaining = remaining_budget_minutes(0.995, 30, already_consumed_minutes=50)
    assert remaining == pytest.approx(216.0 - 50)


def test_remaining_budget_with_new_bad_release():
    # за 60 минут канарейки с error_rate 20% "сожгли" ещё 12 минут бюджета
    remaining = remaining_budget_minutes(
        0.995, 30, already_consumed_minutes=50,
        new_error_rate=0.2, new_window_minutes=60,
    )
    assert remaining == pytest.approx(216.0 - 50 - 12)


def test_decide_continue_when_budget_healthy():
    assert decide(remaining_minutes=200, allowed_minutes=216) == "continue"


def test_decide_pause_when_budget_low():
    assert decide(remaining_minutes=30, allowed_minutes=216) == "pause"


def test_decide_rollback_when_budget_exhausted():
    assert decide(remaining_minutes=-5, allowed_minutes=216) == "rollback"
