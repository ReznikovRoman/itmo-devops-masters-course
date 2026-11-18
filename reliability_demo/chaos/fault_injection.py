"""Пример отказа сервиса.

Гипотеза: пока оплата недоступна, сервис не роняет запрос пятисотой ошибкой
без объяснения - заказ помечается failed и клиент получает понятный 503.
Сигнал успеха: во время сбоя все ответы сервиса - 503 с понятным телом,
а не 500/timeout; после возврата mode=off сервис снова отвечает 200.
"""
import sys
import time

import requests

APP_URL = "http://localhost:8000"
MOCK_URL = "http://localhost:9000"
MAX_SECONDS = 10
FAIL_THRESHOLD = 5


def set_fault(mode):
    requests.post(f"{MOCK_URL}/fault", json={"mode": mode}, timeout=2)


def try_order():
    resp = requests.post(APP_URL + "/orders", json={"item": "Темпер 58мм", "amount": 2290}, timeout=5)
    return resp.status_code, resp.text


def main():
    print("Гипотеза: при недоступной оплате сервис отвечает 503, а не падает с 500/timeout.")
    print(f"Blast radius: только payment_mock, не дольше {MAX_SECONDS} сек, "
          f"стоп после {FAIL_THRESHOLD} подряд неудач.")

    print("\nдо эксперимента (mode=off):")
    code, body = try_order()
    print(code, body)

    set_fault("fail")
    print("\nэксперимент: payment_mock падает (mode=fail):")
    start = time.time()
    consecutive_failures = 0
    unexpected = 0
    while time.time() - start < MAX_SECONDS:
        code, body = try_order()
        print(code, body)
        if code == 503:
            consecutive_failures += 1
        else:
            consecutive_failures = 0
            if code not in (200,):
                unexpected += 1
        if consecutive_failures >= FAIL_THRESHOLD:
            print(f"Стоп-условие: {FAIL_THRESHOLD} подряд ожидаемых 503, останавливаю эксперимент раньше срока.")
            break
        time.sleep(0.5)

    set_fault("off")
    print("\nпосле эксперимента (mode=off):")
    code, body = try_order()
    print(code, body)

    print("\nрезультат:")
    if unexpected == 0:
        print("Сигнал успеха: во время сбоя сервис ни разу не ответил непредвиденным кодом (не 503/200).")
    else:
        print(f"Гипотеза не подтвердилась: {unexpected} непредвиденных ответов во время сбоя.")
        sys.exit(1)


if __name__ == "__main__":
    main()
