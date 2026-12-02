#!/usr/bin/env python3
import argparse


def allowed_downtime_minutes(slo: float, window_days: int) -> float:
    """Сколько всего минут простоя разрешает SLO за окно (обычно месяц)."""
    if not 0 < slo < 1:
        raise ValueError("slo должен быть долей между 0 и 1, например 0.995")
    window_minutes = window_days * 24 * 60
    return (1 - slo) * window_minutes


def remaining_budget_minutes(
    slo: float,
    window_days: int,
    already_consumed_minutes: float,
    new_error_rate: float = 0.0,
    new_window_minutes: float = 0.0,
) -> float:
    """Остаток бюджета ошибок в минутах после добавления свежего наблюдения.

    `error_rate` за новый период наблюдения, например за время канареечного релиза.
    """
    allowed = allowed_downtime_minutes(slo, window_days)
    new_consumed = new_error_rate * new_window_minutes
    return allowed - already_consumed_minutes - new_consumed


def decide(remaining_minutes: float, allowed_minutes: float) -> str:
    """Решение на основе остатка бюджета:

    - rollback - бюджет уже исчерпан, откатываемся
    - pause - бюджет почти исчерпан (<20%), новые релизы фич - стоп, вкладываемся в надёжность
    - continue - можно продолжать выкладку/расширять аудиторию
    """
    if remaining_minutes <= 0:
        return "rollback"
    if remaining_minutes < 0.2 * allowed_minutes:
        return "pause"
    return "continue"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slo", type=float, required=True, help="например 0.995")
    parser.add_argument("--window-days", type=int, default=30)
    parser.add_argument("--already-consumed-minutes", type=float, default=0.0)
    parser.add_argument("--new-error-rate", type=float, default=0.0)
    parser.add_argument("--new-window-minutes", type=float, default=0.0)
    args = parser.parse_args()

    allowed = allowed_downtime_minutes(args.slo, args.window_days)
    remaining = remaining_budget_minutes(
        args.slo,
        args.window_days,
        args.already_consumed_minutes,
        args.new_error_rate,
        args.new_window_minutes,
    )
    decision = decide(remaining, allowed)

    print(f"разрешено простоя за окно: {allowed:.1f} мин")
    print(f"остаток бюджета ошибок:    {remaining:.1f} мин")
    print(f"решение: {decision}")


if __name__ == "__main__":
    main()
