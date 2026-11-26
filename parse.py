import csv
import re
from html.parser import HTMLParser

SRC = "sample.html"
OUT = "result.csv"


class CatalogParser(HTMLParser):
    """Достаёт карточки товаров: название, цену, наличие и ссылку."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items = []
        self.card = None
        self.stack = []  # (tag, field) — чтобы понимать, чей текст сейчас читаем

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()

        if tag == "article" and "card" in classes:
            self.card = {"name": "", "price": "", "stock": "", "link": ""}

        field = None
        for f in ("name", "price", "stock", "link"):
            if f in classes:
                field = f

        if self.card is not None and tag == "a" and field == "link":
            self.card["link"] = attrs.get("href", "")

        self.stack.append((tag, field))

    def handle_data(self, data):
        if self.card is None:
            return
        for _tag, field in reversed(self.stack):
            if field:
                if field != "link":
                    self.card[field] += data
                break

    def handle_endtag(self, tag):
        if self.card is not None and tag == "article":
            self.items.append(self.card)
            self.card = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def price_to_int(text):
    """'1 190 ₽' и '2\u00a0490' -> целое число рублей."""
    digits = re.sub(r"\D", "", text)
    return int(digits) if digits else 0


with open(SRC, encoding="utf-8") as f:
    parser = CatalogParser()
    parser.feed(f.read())

rows = []
for item in parser.items:
    rows.append({
        "Название": clean(item["name"]),
        "Цена, руб": price_to_int(item["price"]),
        "Наличие": clean(item["stock"]),
        "Ссылка": item["link"],
    })

if not rows:
    raise SystemExit("Карточки не найдены — проверьте разметку страницы")

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["Название", "Цена, руб", "Наличие", "Ссылка"], delimiter=";")
    writer.writeheader()
    writer.writerows(rows)

in_stock = [r for r in rows if r["Наличие"] == "В наличии"]
to_order = len(rows) - len(in_stock)
prices = [r["Цена, руб"] for r in rows]
cheapest = min(rows, key=lambda r: r["Цена, руб"])
priciest = max(rows, key=lambda r: r["Цена, руб"])

print(f"{'Товар':<26}{'Цена':>8}  {'Наличие'}")
print("-" * 48)
for r in rows:
    print(f"{r['Название']:<26}{r['Цена, руб']:>8}  {r['Наличие']}")

print("-" * 48)
print(f"Всего позиций: {len(rows)} · в наличии: {len(in_stock)} · под заказ: {to_order}")
print(f"Сумма прайса: {sum(prices):,} ₽".replace(",", " "))
print(f"Средняя цена: {sum(prices) / len(prices):,.0f} ₽".replace(",", " "))
print(f"Минимум: {cheapest['Название']} — {cheapest['Цена, руб']} ₽")
print(f"Максимум: {priciest['Название']} — {priciest['Цена, руб']} ₽")
print(f"\nСохранено в {OUT}: {len(rows)} строк")
