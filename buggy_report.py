import csv

total = 0
rows = []

with open("sales.csv") as f:
    for row in csv.DictReader(f, delimiter=";"):
        rows.append(row)

for r in rows:
    price = float(r["Цена"])
    qty = int(r["Количество"])
    total += price / qty

by_month = {}
for r in rows:
    key = r["Дата"][3:5]
    by_month[key] = by_month.get(key, 0) + float(r["Цена"])

with open("report.csv", "w") as out:
    w = csv.writer(out, delimiter=";")
    w.writerow(["Показатель", "Значение"])
    w.writerow(["Итого, руб", total])
    for k, v in by_month.items():
        w.writerow([k, v])

print("Готово. Итого:", total)
