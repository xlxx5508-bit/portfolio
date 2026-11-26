import csv
from datetime import datetime

SRC = "sales.csv"
OUT = "report.csv"


def read_rows(path):
    """Читаем файл в той кодировке, в которой он реально сохранён."""
    for enc in ("utf-8-sig", "cp1251"):
        try:
            with open(path, encoding=enc, newline="") as f:
                return list(csv.DictReader(f, delimiter=";"))
        except UnicodeDecodeError:
            continue
    raise SystemExit("Не удалось прочитать файл: неизвестная кодировка")


def to_money(value):
    """'2 190,00' / '2\u00a0190,00' / '890,00 ₽' -> 2190.0"""
    s = (value or "").strip()
    for junk in ("\u00a0", " ", "\u2009", "₽", "руб."):
        s = s.replace(junk, "")
    s = s.replace(",", ".")
    return float(s) if s else 0.0


def to_qty(value):
    s = (value or "").strip().replace("\u00a0", "").replace(" ", "")
    return int(float(s)) if s else 0


def month_of(date_str):
    """'05.01.2026' -> '2026-01' (сортируется как надо)."""
    return datetime.strptime(date_str.strip(), "%d.%m.%Y").strftime("%Y-%m")


def money(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",")


rows = read_rows(SRC)

total = 0.0
by_month = {}
skipped = 0

for line_no, r in enumerate(rows, start=2):
    qty = to_qty(r["Количество"])
    if qty <= 0:
        skipped += 1
        print(f"строка {line_no}: количество {qty}, пропускаю")
        continue
    price = to_money(r["Цена"])
    amount = price * qty
    total += amount
    key = month_of(r["Дата"])
    by_month[key] = by_month.get(key, 0.0) + amount

with open(OUT, "w", encoding="utf-8-sig", newline="") as out:
    w = csv.writer(out, delimiter=";")
    w.writerow(["Показатель", "Значение"])
    w.writerow(["Итого, руб", money(total)])
    for key in sorted(by_month):
        w.writerow([key, money(by_month[key])])

print(f"Итого: {money(total)} ₽")
print(f"Пропущено строк с нулевым количеством: {skipped}")
print(f"Отчёт сохранён в {OUT}")
