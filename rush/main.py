https://www.online-python.com/8vjp99EVv0


""" Guitar Shop Manager (Fender / Ibanez / Gibson) """
import json

DATA_FILE = "shop.json"
BRANDS = ["Fender", "Ibanez", "Gibson"]
TYPES = ["electric", "acoustic", "bass"]
MAX_QTY = 5
DISCOUNT_MIN, DISCOUNT_RATE = 50000, 0.10

guitars = []     # list of dicts: id, brand, model, type, price, stock, sold, revenue
customers = {}   # dict: customer name -> total spent (THB)


def read_int(prompt, low, high=None):
    """Ask until the user enters a whole number in [low, high]."""
    while True:
        try:
            n = int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")
            continue
        if n < low or (high is not None and n > high):
            print(f"Value must be {low}-{high if high is not None else 'any'}.")
        else:
            return n


def read_text(prompt):
    while True:
        text = input(prompt).strip()
        if text:
            return text
        print("Input cannot be empty.")


def choose(options):
    """Show numbered options, return the chosen one."""
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}")
    return options[read_int("Choose: ", 1, len(options)) - 1]


def find_guitar(gid):
    return next((g for g in guitars if g["id"] == gid), None)


def calc_total(price, qty):
    """Return (total, discount); big orders get a discount."""
    subtotal = price * qty
    discount = subtotal * DISCOUNT_RATE if subtotal >= DISCOUNT_MIN else 0
    return subtotal - discount, discount


def show(items):
    print(f"Matching records: {len(items)}")
    for g in items:
        print(f"[{g['id']}] {g['brand']} {g['model']} ({g['type']}) "
              f"- {g['price']:,} THB - stock {g['stock']}")


def add_guitar():
    print("Brand:")
    brand = choose(BRANDS)                                   # rule: only 3 brands
    model = read_text("Model: ")
    if any(g["brand"] == brand and g["model"].lower() == model.lower() for g in guitars):
        print("Rejected: this guitar already exists.")       # rule: no duplicates
        return
    print("Type:")
    gtype = choose(TYPES)
    price = read_int("Price (THB): ", 1)                     # rule: price > 0
    stock = read_int("Stock: ", 0, 100)
    new_id = max([g["id"] for g in guitars], default=0) + 1
    guitars.append({"id": new_id, "brand": brand, "model": model, "type": gtype,
                    "price": price, "stock": stock, "sold": 0, "revenue": 0})
    print("Guitar added successfully!")


def update_guitar():
    g = find_guitar(read_int("Guitar ID: ", 1))
    if g is None:
        print("Guitar not found.")
    elif choose(["Change price", "Restock"]) == "Change price":
        g["price"] = read_int("New price (THB): ", 1)
        print("Price updated.")
    else:
        g["stock"] += read_int("Units to add: ", 1, 100)
        print(f"New stock: {g['stock']}")


def remove_guitar():
    g = find_guitar(read_int("Guitar ID: ", 1))
    if g is None:
        print("Guitar not found.")
    elif g["stock"] > 0:                                     # rule: only remove sold-out
        print("Rejected: guitar still in stock.")
    else:
        guitars.remove(g)
        print("Guitar removed.")


def sell_guitar():
    name = read_text("Customer name: ").title()
    g = find_guitar(read_int("Guitar ID: ", 1))
    if g is None:
        print("Guitar not found.")
        return
    if g["stock"] == 0:                                      # rule: out of stock
        print("Rejected: out of stock.")
        return
    qty = read_int(f"Quantity (max {MAX_QTY}): ", 1, MAX_QTY)
    if qty > g["stock"]:                                     # rule: not enough stock
        print(f"Rejected: only {g['stock']} left.")
        return
    total, discount = calc_total(g["price"], qty)
    g["stock"] -= qty
    g["sold"] += qty
    g["revenue"] += total
    customers[name] = customers.get(name, 0) + total
    print(f"Sold {qty} x {g['brand']} {g['model']} to {name}: {total:,.0f} THB"
          + (f" (discount -{discount:,.0f})" if discount else ""))


def search_guitars():
    """Processing 1: multi-filter search."""
    print("Brand:")
    brand = choose(["All"] + BRANDS)
    print("Type:")
    gtype = choose(["All"] + TYPES)
    limit = read_int("Max price (0 = no limit): ", 0)
    show([g for g in guitars
          if brand in ("All", g["brand"]) and gtype in ("All", g["type"])
          and (limit == 0 or g["price"] <= limit)])


def sort_guitars():
    """Processing 2: sort by chosen field."""
    keys = {"Price low-high": ("price", False), "Price high-low": ("price", True),
            "Stock": ("stock", False), "Best selling": ("sold", True)}
    field, rev = keys[choose(list(keys))]
    show(sorted(guitars, key=lambda g: g[field], reverse=rev))


def report():
    """Processing 3: totals, averages, max/min, revenue per brand."""
    if not guitars:
        print("No data.")
        return
    print(f"Models: {len(guitars)} | Units in stock: {sum(g['stock'] for g in guitars)}"
          f" | Avg price: {sum(g['price'] for g in guitars) / len(guitars):,.0f} THB")
    top = max(guitars, key=lambda g: g["price"])
    low = min(guitars, key=lambda g: g["price"])
    print(f"Most expensive: {top['brand']} {top['model']} | Cheapest: {low['brand']} {low['model']}")
    for brand in BRANDS:
        money = sum(g["revenue"] for g in guitars if g["brand"] == brand)
        print(f"  {brand} revenue: {money:,.0f} THB")
    if customers:
        best = max(guitars, key=lambda g: g["sold"])
        vip = max(customers, key=customers.get)
        print(f"Best seller: {best['brand']} {best['model']} ({best['sold']}) | "
              f"Top customer: {vip} ({customers[vip]:,.0f} THB)")
    for g in guitars:
        if g["stock"] <= 2:
            print(f"  Low stock: {g['brand']} {g['model']} ({g['stock']} left)")


def save_data():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"guitars": guitars, "customers": customers}, f, indent=2)
        print("Data saved.")
    except OSError as err:
        print(f"Could not save: {err}")


def load_data():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        guitars.extend(data["guitars"])
        customers.update(data["customers"])
    except FileNotFoundError:
        pass
    except (OSError, ValueError, KeyError):
        print("Save file unreadable; starting fresh.")


def sample_data():
    for i, (b, m, t, p, s) in enumerate([
            ("Fender", "Stratocaster", "electric", 28900, 4),
            ("Fender", "Precision Bass", "bass", 31900, 2),
            ("Ibanez", "RG550", "electric", 32000, 3),
            ("Ibanez", "AW54", "acoustic", 9900, 6),
            ("Gibson", "Les Paul Standard", "electric", 89000, 2),
            ("Gibson", "J-45", "acoustic", 82000, 1)], 1):
        guitars.append({"id": i, "brand": b, "model": m, "type": t,
                        "price": p, "stock": s, "sold": 0, "revenue": 0})


MENU = """
===== FENDER | IBANEZ | GIBSON GUITAR SHOP =====
1. Add guitar          6. Sell guitar
2. View catalogue      7. Search / filter
3. Update guitar       8. Sort guitars
4. Remove guitar       9. Report
5. Save data           0. Exit"""

ACTIONS = {1: add_guitar, 2: lambda: show(guitars), 3: update_guitar, 4: remove_guitar,
           5: save_data, 6: sell_guitar, 7: search_guitars, 8: sort_guitars, 9: report}


def main():
    load_data()
    if not guitars:
        sample_data()
    while True:
        print(MENU)
        choice = read_int("Choose: ", 0, 9)
        if choice == 0:
            save_data()
            print("Goodbye!")
            break
        ACTIONS[choice]()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
        
