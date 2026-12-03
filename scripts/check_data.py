"""Quick sanity check of the seeded fill-rate storylines in the generated CSVs."""
import csv
from collections import defaultdict
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "workshop_guide" / "data"
orders = {r["ORDER_ID"]: r for r in csv.DictReader(open(D / "RAW_SALES_ORDERS.csv"))}
lines = {r["LINE_ID"]: r for r in csv.DictReader(open(D / "RAW_SALES_ORDER_LINES.csv")) if r["SHIPPED_QTY"] != ""}
prod = {r["SKU"]: r["PRODUCT_LINE"] for r in csv.DictReader(open(D / "RAW_PRODUCTS.csv"))}

tot, keystone, by_line, by_cust = (defaultdict(lambda: [0, 0]) for _ in range(4))
for r in lines.values():
    o = orders[r["ORDER_ID"]]
    m, q, s = o["ORDER_DATE"][:7], int(r["ORDERED_QTY"]), int(r["SHIPPED_QTY"])
    for k in ("ALL", m):
        tot[k][0] += q; tot[k][1] += s
    if m >= "2026-09":
        by_cust[o["CUSTOMER_ID"]][0] += q; by_cust[o["CUSTOMER_ID"]][1] += s
    if o["CUSTOMER_ID"] == "C-1004":
        keystone[m][0] += q; keystone[m][1] += s
    if m >= "2026-08":
        ln = prod[r["SKU"].strip().upper()]
        by_line[ln][0] += q; by_line[ln][1] += s

f = lambda v: f"{v[1] / v[0]:.1%}"
print("overall", f(tot["ALL"]))
print("monthly", {k: f(v) for k, v in sorted(tot.items()) if k != "ALL"})
print("C-1004 ", {k: f(v) for k, v in sorted(keystone.items()) if k >= "2026-05"})
print("lines since Aug-26", {k: f(v) for k, v in by_line.items()})
print("customers since Sep-26", {k: f(v) for k, v in sorted(by_cust.items())})
