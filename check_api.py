import sys
import time
import uuid

import requests

BASE = "http://127.0.0.1:8000"


def check(condition, message):
    if not condition:
        print("ОШИБКА:", message)
        sys.exit(1)
    print("OK:", message)


for _ in range(30):
    try:
        requests.get(f"{BASE}/docs", timeout=2)
        break
    except requests.ConnectionError:
        time.sleep(1)
else:
    check(False, "API не отвечает")

author = "check-" + uuid.uuid4().hex[:8]
payload = {"title": "Велосипед", "description": "Почти новый", "price": 100.0, "author": author}

r = requests.post(f"{BASE}/advertisement", json=payload)
check(r.status_code == 201, "создание объявления")
ad_id = r.json()["id"]

r = requests.get(f"{BASE}/advertisement/{ad_id}")
check(r.status_code == 200 and r.json()["author"] == author, "получение по id")

r = requests.get(f"{BASE}/advertisement", params={"author": author})
check(r.status_code == 200 and any(a["id"] == ad_id for a in r.json()), "поиск находит объявление")

r = requests.patch(f"{BASE}/advertisement/{ad_id}", json={"price": 150.0})
check(r.status_code == 200 and r.json()["price"] == 150.0, "изменение цены")

r = requests.patch(f"{BASE}/advertisement/{ad_id}", json={"price": -5})
check(r.status_code == 422, "отрицательная цена отклоняется")

r = requests.delete(f"{BASE}/advertisement/{ad_id}")
check(r.status_code == 204, "удаление")

r = requests.get(f"{BASE}/advertisement/{ad_id}")
check(r.status_code == 404, "после удаления получаем 404")

r = requests.get(f"{BASE}/advertisement", params={"author": author})
check(r.status_code == 200 and r.json() == [], "повторный поиск ничего не находит")

print("Все проверки прошли.")