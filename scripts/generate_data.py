"""Generate the MEVO_HOL synthetic dataset (fill-rate theme) for the Mevotech HOL.

Deterministic (seeded). Writes CSVs to workshop_guide/data/.

Seeded storylines:
  * Network fill rate ~92% vs 94% target.
  * Contracted customer C-1004 (Keystone Fleet Parts) slips from ~96% to <90% in Sep-Dec 2026.
  * Wheel hub assemblies sourced from S-05 (Pune, India) hit by supplier delays from Aug 2026.
  * Seasonal spikes: spring suspension season (Mar-May) and pre-winter (Oct-Nov).
  * Bronze is "raw": ~2% lowercase / padded SKU codes, ~40 re-delivered duplicate order lines,
    and open (unshipped) lines in the final days.
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(1982)  # Mevotech founded 1982
OUT = Path(__file__).resolve().parents[1] / "workshop_guide" / "data"
OUT.mkdir(parents=True, exist_ok=True)

START = date(2025, 1, 1)
END = date(2026, 12, 15)


def write(name, header, rows):
    with open(OUT / f"{name}.csv", "w", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name:28s} {len(rows):>6,} rows")


def load_ts(d):
    return (datetime.combine(d, datetime.min.time()) + timedelta(hours=2, minutes=random.randint(0, 59))).strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- dimensions
SUPPLIERS = [
    ("S-01", "Ningbo Chassis Components Co.", "China", 75, 0.93),
    ("S-02", "Zhejiang Steering Systems Ltd.", "China", 85, 0.90),
    ("S-03", "Wuhu Forged Suspension Parts", "China", 90, 0.88),
    ("S-04", "Chennai Driveline Industries", "India", 100, 0.86),
    ("S-05", "Pune Precision Bearings Pvt. Ltd.", "India", 110, 0.79),
    ("S-06", "Taichung Friction Materials", "Taiwan", 65, 0.95),
    ("S-07", "Qingdao Ball Joint Manufacturing", "China", 80, 0.91),
    ("S-08", "Gujarat Steel Linkages", "India", 95, 0.89),
]
write("RAW_SUPPLIERS", ["SUPPLIER_ID", "SUPPLIER_NAME", "COUNTRY", "AVG_LEAD_TIME_DAYS", "ON_TIME_DELIVERY_PCT", "RECORD_SOURCE", "LOAD_TS"],
      [list(s) + ["QUANTUM_ERP", load_ts(START)] for s in SUPPLIERS])

WAREHOUSES = [
    ("WH-MIS", "Mississauga Distribution Centre", "Mississauga", "ON", "Canada"),
    ("WH-TOR", "Toronto Bridgeland DC", "Toronto", "ON", "Canada"),
    ("WH-USM", "US Midwest DC", "Indianapolis", "IN", "USA"),
    ("WH-USW", "US West DC", "Reno", "NV", "USA"),
]
write("RAW_WAREHOUSES", ["WAREHOUSE_ID", "WAREHOUSE_NAME", "CITY", "STATE_PROVINCE", "COUNTRY", "RECORD_SOURCE", "LOAD_TS"],
      [list(w) + ["QUANTUM_ERP", load_ts(START)] for w in WAREHOUSES])

# (product_line, sku_prefix, supplier, cost range, n_skus, seasonality key)
LINES = [
    ("Control Arms", "CA", "S-01", (38, 72), 7, "spring"),
    ("Ball Joints", "BJ", "S-07", (14, 30), 6, "spring"),
    ("Outer Tie Rods", "TR", "S-02", (11, 22), 5, "spring"),
    ("Inner Tie Rods", "IT", "S-02", (13, 26), 4, "spring"),
    ("Stabilizer Links", "SL", "S-08", (7, 15), 5, "spring"),
    ("Wheel Hub Assemblies", "HA", "S-05", (45, 95), 7, "winter"),
    ("TTX Brake Pads", "BP", "S-06", (18, 34), 6, "flat"),
]
BRANDS = ["TTX", "Supreme", "Original Grade"]
SEGMENTS = ["Light Truck", "Passenger Car", "SUV/Crossover", "Heavy Duty Fleet", "Police/Emergency"]
products = []
for line, pfx, sup, (lo, hi), n, season in LINES:
    for i in range(n):
        sku = f"MVT-{pfx}-{1001 + i * 7}"
        brand = "TTX" if pfx == "BP" else BRANDS[i % 3]
        cost = round(random.uniform(lo, hi) * (1.25 if brand == "TTX" else 1.0 if brand == "Supreme" else 0.8), 2)
        price = round(cost * random.uniform(1.65, 2.1), 2)
        seg = random.choice(SEGMENTS)
        desc = f"{brand} {line[:-1] if line.endswith('s') else line} - {seg}"
        status = "Active" if i < n - 1 else random.choice(["Active", "New Release"])
        products.append(dict(SKU=sku, LINE=line, BRAND=brand, DESC=desc, SEG=seg, COST=cost, PRICE=price, SUP=sup, SEASON=season, STATUS=status))
write("RAW_PRODUCTS", ["SKU", "PRODUCT_LINE", "BRAND", "PRODUCT_DESCRIPTION", "VEHICLE_SEGMENT", "UNIT_COST", "LIST_PRICE", "SUPPLIER_ID", "LIFECYCLE_STATUS", "RECORD_SOURCE", "LOAD_TS"],
      [[p["SKU"], p["LINE"], p["BRAND"], p["DESC"], p["SEG"], p["COST"], p["PRICE"], p["SUP"], p["STATUS"], "QUANTUM_ERP", load_ts(START)] for p in products])

# (id, name, channel, country, state, contracted, target, penalty pct, account mgr, size weight)
CUSTOMERS = [
    ("C-1001", "Great Lakes Auto Parts Supply", "Warehouse Distributor", "USA", "MI", True, 0.95, 0.03, "Dana Whitfield", 9),
    ("C-1002", "Heartland Parts Alliance", "Program Group", "USA", "OH", True, 0.94, 0.02, "Dana Whitfield", 10),
    ("C-1003", "Coastal Auto Retail Group", "Retail Chain", "USA", "FL", True, 0.95, 0.025, "Marco Bellini", 8),
    ("C-1004", "Keystone Fleet Parts Co.", "Fleet", "USA", "PA", True, 0.95, 0.04, "Priya Raman", 8),
    ("C-1005", "Lone Star Undercar Distributors", "Warehouse Distributor", "USA", "TX", True, 0.94, 0.02, "Marco Bellini", 7),
    ("C-1006", "Pacific Northwest Parts Depot", "Warehouse Distributor", "USA", "WA", False, 0.94, 0.0, "Jordan Lee", 5),
    ("C-1007", "Rocky Mountain Fleet Services", "Fleet", "USA", "CO", False, 0.94, 0.0, "Jordan Lee", 3),
    ("C-1008", "Sunbelt Auto Parts Inc.", "Retail Chain", "USA", "GA", True, 0.94, 0.02, "Priya Raman", 7),
    ("C-1009", "Mid-Atlantic Chassis Supply", "Warehouse Distributor", "USA", "VA", False, 0.94, 0.0, "Dana Whitfield", 4),
    ("C-1010", "Desert Valley Auto Parts", "Warehouse Distributor", "USA", "AZ", False, 0.94, 0.0, "Marco Bellini", 3),
    ("C-1011", "Metro Transit Maintenance Authority", "Fleet", "USA", "IL", True, 0.96, 0.05, "Priya Raman", 4),
    ("C-1012", "Bayou Parts & Service", "Warehouse Distributor", "USA", "LA", False, 0.94, 0.0, "Jordan Lee", 2),
    ("C-1013", "Northern Plains Parts Co-op", "Program Group", "USA", "MN", False, 0.94, 0.0, "Dana Whitfield", 3),
    ("C-1014", "Golden State Undercar Supply", "Warehouse Distributor", "USA", "CA", False, 0.94, 0.0, "Jordan Lee", 4),
    ("C-1015", "Ontario Automotive Wholesale", "Warehouse Distributor", "Canada", "ON", True, 0.94, 0.02, "Sophie Tremblay", 6),
    ("C-1016", "Quebec Pieces d'Auto Distribution", "Warehouse Distributor", "Canada", "QC", False, 0.94, 0.0, "Sophie Tremblay", 3),
    ("C-1017", "Prairie Fleet & Ag Parts", "Fleet", "Canada", "AB", False, 0.94, 0.0, "Sophie Tremblay", 2),
    ("C-1018", "Maritime Auto Parts Supply", "Warehouse Distributor", "Canada", "NS", False, 0.94, 0.0, "Sophie Tremblay", 2),
    ("C-1019", "BC Coastal Parts Network", "Retail Chain", "Canada", "BC", False, 0.94, 0.0, "Sophie Tremblay", 2),
    ("C-1020", "Northland Police & Fleet Upfitters", "Fleet", "Canada", "ON", True, 0.96, 0.05, "Sophie Tremblay", 2),
]
write("RAW_CUSTOMERS", ["CUSTOMER_ID", "CUSTOMER_NAME", "CHANNEL", "COUNTRY", "STATE_PROVINCE", "IS_CONTRACTED", "CONTRACT_FILL_RATE_TARGET", "PENALTY_RATE_PCT", "ACCOUNT_MANAGER", "RECORD_SOURCE", "LOAD_TS"],
      [[c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], "SALESFORCE", load_ts(START)] for c in CUSTOMERS])


# ---------------------------------------------------------------- availability model
def season_mult(season, d):
    m = d.month
    if season == "spring":
        return {3: 1.35, 4: 1.5, 5: 1.35, 6: 1.1, 10: 1.15, 11: 1.2}.get(m, 0.9)
    if season == "winter":
        return {10: 1.3, 11: 1.45, 12: 1.4, 1: 1.3, 2: 1.15}.get(m, 0.85)
    return 1.0


def availability(p, d):
    """Probability-ish fraction of an ordered line we can ship for this SKU on date d."""
    base = 0.95
    s = season_mult(p["SEASON"], d)
    base -= max(0, s - 1.0) * 0.16  # seasonal demand strains stock
    if p["SUP"] == "S-05" and d >= date(2026, 8, 1):
        base -= 0.13  # Pune bearing supplier delay
    if p["SUP"] == "S-03":
        base -= 0.02
    if p["LINE"] == "TTX Brake Pads" and d >= date(2026, 5, 1):
        base -= 0.05  # TTX demand outpacing supply after launch push
    return max(0.45, min(0.995, base))


# ---------------------------------------------------------------- orders
cust_weights = [c[9] for c in CUSTOMERS]
cust_by_id = {c[0]: c for c in CUSTOMERS}
SHORT_REASONS_GENERIC = ["STOCKOUT", "STOCKOUT", "STOCKOUT", "ALLOCATION", "QUALITY_HOLD"]
orders, lines = [], []
oid, lid = 500000, 1
d = START
while d <= END:
    if d.weekday() < 5:
        n_orders = random.randint(2, 5)
        for _ in range(n_orders):
            oid += 1
            cust = random.choices(CUSTOMERS, weights=cust_weights)[0]
            wh = random.choice(["WH-MIS", "WH-TOR"]) if cust[3] == "Canada" else random.choice(["WH-USM", "WH-USW", "WH-MIS"])
            otype = random.choices(["Stock", "Emergency", "Program"], weights=[70, 18, 12])[0]
            status = "Open" if d > END - timedelta(days=2) else "Shipped"
            orders.append([f"SO-{oid}", cust[0], d.isoformat(), wh, f"PO{random.randint(100000, 999999)}", otype, status, "QUANTUM_ERP", load_ts(d)])
            for p in random.sample(products, random.randint(1, 4)):
                lid += 1
                qty = max(10, int(random.lognormvariate(3.3, 0.7) * 8 * season_mult(p["SEASON"], d) * (1.4 if cust[2] == "Program Group" else 1)))
                av = availability(p, d)
                if cust[0] == "C-1004" and d >= date(2026, 9, 1):
                    av -= 0.07  # Keystone mix skews to hub assemblies + emergency orders
                if otype == "Emergency":
                    av -= 0.03
                if random.random() < 0.62 and av > 0.9:
                    shipped = qty
                else:
                    shipped = max(0, min(qty, round(qty * random.gauss(av, 0.08))))
                reason = ""
                if shipped < qty:
                    reason = "SUPPLIER_DELAY" if (p["SUP"] == "S-05" and d >= date(2026, 8, 1) and random.random() < 0.7) else random.choice(SHORT_REASONS_GENERIC)
                ship_date = d if random.random() < 0.86 else d + timedelta(days=1 if d.weekday() < 4 else 3)
                price = round(p["PRICE"] * random.uniform(0.82, 0.95), 2)
                sku = p["SKU"]
                r = random.random()
                if r < 0.012:
                    sku = sku.lower()
                elif r < 0.022:
                    sku = f" {sku} "
                if status == "Open":
                    lines.append([f"SOL-{lid}", f"SO-{oid}", sku, qty, "", price, "", "", "QUANTUM_ERP", load_ts(d)])
                else:
                    lines.append([f"SOL-{lid}", f"SO-{oid}", sku, qty, shipped, price, ship_date.isoformat(), reason, "QUANTUM_ERP", load_ts(ship_date)])
    d += timedelta(days=1)

# re-delivered duplicates (same line id, later load) - Silver must dedupe on latest LOAD_TS
for row in random.sample([r for r in lines if r[4] != ""], 40):
    dup = list(row)
    dup[9] = (datetime.strptime(row[9], "%Y-%m-%d %H:%M:%S") + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    lines.append(dup)

write("RAW_SALES_ORDERS", ["ORDER_ID", "CUSTOMER_ID", "ORDER_DATE", "WAREHOUSE_ID", "CUSTOMER_PO", "ORDER_TYPE", "ORDER_STATUS", "RECORD_SOURCE", "LOAD_TS"], orders)
write("RAW_SALES_ORDER_LINES", ["LINE_ID", "ORDER_ID", "SKU", "ORDERED_QTY", "SHIPPED_QTY", "UNIT_PRICE", "SHIP_DATE", "SHORT_SHIP_REASON", "RECORD_SOURCE", "LOAD_TS"], lines)

# ---------------------------------------------------------------- inventory (weekly, network level)
order_date_by_id = {o[0]: date.fromisoformat(o[2]) for o in orders}
weekly_actual = {}
for ln in lines:
    od = order_date_by_id[ln[1]]
    k = (od - timedelta(days=od.weekday()), ln[2].strip().upper())
    weekly_actual[k] = weekly_actual.get(k, 0) + int(ln[3])
inv = []
wk = START - timedelta(days=START.weekday())
while wk <= END:
    for p in products:
        av = availability(p, wk)
        trailing = [weekly_actual.get((wk - timedelta(days=7 * i), p["SKU"]), 0) for i in range(1, 5)]
        weekly_demand = max(20, int(sum(trailing) / 4)) if any(trailing) else int(200 * season_mult(p["SEASON"], wk))
        safety = int(weekly_demand * 3)
        cover_weeks = max(0.3, (av - 0.70) * 25 * random.uniform(0.8, 1.2))
        alloc = int(weekly_demand * random.uniform(0.3, 0.7))
        on_hand = alloc + int(weekly_demand * cover_weeks)
        on_order = int(weekly_demand * random.uniform(6, 12)) if av < 0.9 else int(weekly_demand * random.uniform(3, 7))
        inv.append([wk.isoformat(), p["SKU"], on_hand, alloc, on_order, safety, "QUANTUM_ERP", load_ts(wk)])
    wk += timedelta(days=7)
write("RAW_INVENTORY_SNAPSHOTS", ["SNAPSHOT_DATE", "SKU", "ON_HAND_QTY", "ALLOCATED_QTY", "ON_ORDER_QTY", "SAFETY_STOCK_QTY", "RECORD_SOURCE", "LOAD_TS"], inv)

# ---------------------------------------------------------------- purchase orders
pos, pid = [], 70000
sup_by_id = {s[0]: s for s in SUPPLIERS}
d = START
while d <= END:
    for p in random.sample(products, 4):
        pid += 1
        s = sup_by_id[p["SUP"]]
        lead = s[3]
        promised = d + timedelta(days=lead)
        delay = max(0, int(random.gauss(4, 6))) if random.random() > s[4] else 0
        if p["SUP"] == "S-05" and promised >= date(2026, 7, 15):
            delay += random.randint(25, 55)
        received = promised + timedelta(days=delay)
        qty = random.choice([500, 750, 1000, 1500, 2000])
        if received > END:
            status, rdate, rqty = ("Delayed" if promised < END else "In Transit"), "", 0
        else:
            status, rdate, rqty = "Received", received.isoformat(), int(qty * random.uniform(0.97, 1.0))
        pos.append([f"PO-{pid}", p["SUP"], p["SKU"], d.isoformat(), promised.isoformat(), rdate, qty, rqty, round(p["COST"], 2), status, "QUANTUM_ERP", load_ts(d)])
    d += timedelta(days=7)
write("RAW_PURCHASE_ORDERS", ["PO_ID", "SUPPLIER_ID", "SKU", "PO_DATE", "PROMISED_DATE", "RECEIVED_DATE", "QTY_ORDERED", "QTY_RECEIVED", "UNIT_COST", "PO_STATUS", "RECORD_SOURCE", "LOAD_TS"], pos)

# ---------------------------------------------------------------- manual forecast (monthly, planner Excel upload)
actual = {}
for ln in lines:
    pass
order_date = {o[0]: o[2] for o in orders}
for ln in lines:
    m = order_date[ln[1]][:7]
    k = (m, ln[2].strip().upper())
    actual[k] = actual.get(k, 0) + int(ln[3])
fc = []
m = date(2025, 1, 1)
while m <= date(2027, 3, 1):
    for p in products:
        a = actual.get((m.strftime("%Y-%m"), p["SKU"]), int(110 * season_mult(p["SEASON"], m)))
        bias = 0.82 if p["SEASON"] == "winter" else 1.12 if p["SEASON"] == "spring" and m.month in (6, 7, 8) else 1.0
        fc.append([m.isoformat(), p["SKU"], max(0, int(a * bias * random.uniform(0.8, 1.2))), "Demand Planning Excel", "QUANTUM_ERP", load_ts(m)])
    m = date(m.year + (m.month // 12), m.month % 12 + 1, 1)
write("RAW_MANUAL_FORECAST", ["FORECAST_MONTH", "SKU", "FORECAST_QTY", "FORECAST_SOURCE", "RECORD_SOURCE", "LOAD_TS"], fc)

# ---------------------------------------------------------------- unstructured: contracts
contracted = [c for c in CUSTOMERS if c[5]]
contracts = []
for i, c in enumerate(contracted, 1):
    contracts.append([f"CTR-{i:03d}", c[0], "Master Supply Agreement", f"{2024 + (i % 2)}-0{1 + i % 9}-01",
        f"Mevotech LP agrees to maintain a minimum order fill rate of {c[6]:.0%} measured monthly as total units shipped divided by total units ordered across all stock and program orders placed by {c[1].rstrip('.')}. "
        f"Emergency orders are measured separately and excluded from the monthly fill-rate calculation unless they exceed 20% of monthly order volume. "
        f"If the monthly fill rate falls below {c[6]:.0%}, Mevotech shall issue a credit equal to {c[7]:.1%} of the invoiced value of all units shipped to {c[1].rstrip('.')} in that month. "
        f"Two consecutive months below target trigger a formal service review with the {c[2].lower()} account team; three consecutive months allow {c[1]} to re-source affected product lines without penalty."])
    contracts.append([f"CTR-{i:03d}-A", c[0], "Service Level Amendment", f"2026-0{1 + i % 6}-15",
        f"This amendment to the agreement with {c[1].rstrip('.')} clarifies that orders must ship same day when received before 2:00 PM local time at the assigned distribution centre, and next business day otherwise. "
        f"Back-ordered quantities shipped within 5 business days count toward the original order's fill rate only for {random.choice(['wheel hub assemblies', 'control arms', 'TTX brake pads'])}. "
        f"Fill-rate credits are capped at {random.choice([3, 4, 5])}% of quarterly purchases and are settled quarterly against open invoices. Disputes must be raised within 30 days of the monthly scorecard."])
contracts.append(["CTR-POL-01", "", "Internal Fill Rate Policy", "2025-01-01",
    "Mevotech's network fill-rate target is 94% for all customers, contracted or not. Any customer below 94% in a month is flagged red on the weekly service scorecard. "
    "Customer Service must open a short-ship case for every line shipped below 80% of ordered quantity. Supply Chain reviews all red-flag customers every Monday and Finance accrues penalty exposure monthly for contracted accounts."])
contracts.append(["CTR-POL-02", "", "Internal Allocation Policy", "2025-06-01",
    "When available stock is insufficient to fill all open orders for a SKU, allocation priority is: 1) contracted customers with penalty clauses, 2) program group members, 3) emergency fleet orders, 4) all other stock orders. "
    "Allocation overrides require approval from the Director of Supply Chain and must be logged with reason code ALLOCATION."])
write("CUSTOMER_CONTRACTS", ["DOC_ID", "CUSTOMER_ID", "DOC_TYPE", "EFFECTIVE_DATE", "CONTENT"], contracts)

# ---------------------------------------------------------------- unstructured: short-ship case notes
short_lines = [ln for ln in lines if ln[4] != "" and int(ln[4]) < 0.8 * int(ln[3])]
order_cust = {o[0]: o[1] for o in orders}
keystone_recent = [ln for ln in short_lines if order_cust[ln[1]] == "C-1004" and order_date[ln[1]] >= "2026-09-01"]
others = [ln for ln in short_lines if ln not in keystone_recent]
picks = sorted(random.sample(others, 26) + random.sample([ln for ln in others if order_date[ln[1]] >= "2026-08-01"], 10) + random.sample(keystone_recent, 4),
               key=lambda r: order_date[r[1]])
prod_by_sku = {p["SKU"]: p for p in products}
TEMPLATES = {
    "SUPPLIER_DELAY": [
        "Customer called about order {o}: only {s} of {q} units of {sku} ({line}) shipped. Root cause is the late container from {sup}; inbound PO pushed {days} days. Offered partial back-order and a 5-day ETA. Customer {mood}.",
        "Short shipment on {o} for {sku}. Hub assembly stock depleted at the DC while the {sup} shipment is held at port. Customer asked whether an alternate SKU is available; Engineering confirmed no direct interchange for this application. Escalated to supply chain.",
    ],
    "STOCKOUT": [
        "{cust} reported a short ship on {o}: {s}/{q} units of {sku}. Stock was consumed by a spring program order earlier in the week. Forecast for {line} under-called seasonal demand. Back-order created; customer {mood}.",
        "Order {o} shipped incomplete. {sku} showed available in the ERP at order entry but had a cycle-count adjustment overnight. Inventory accuracy issue flagged to the warehouse manager. Customer {mood}.",
    ],
    "ALLOCATION": [
        "Order {o} for {cust} was short-shipped on {sku} ({s}/{q}) due to allocation priority to a contracted account with penalty terms. Account manager notified the customer, who {mood}.",
    ],
    "QUALITY_HOLD": [
        "Quality hold on lot of {sku} after a technician complaint about grease fitting thread damage. {s} of {q} units shipped from unaffected lots on {o}. QA expects release within 72 hours. Customer {mood}.",
    ],
}
MOODS = ["accepted the back-order", "was frustrated and mentioned evaluating another supplier", "requested a credit", "asked for a weekly status update",
         "noted this is the third short ship this quarter", "was understanding"]
notes = []
for i, ln in enumerate(picks, 1):
    p = prod_by_sku.get(ln[2].strip().upper())
    reason = ln[7] if ln[7] in TEMPLATES else "STOCKOUT"
    cust = cust_by_id[order_cust[ln[1]]]
    text = random.choice(TEMPLATES[reason]).format(o=ln[1], s=ln[4], q=ln[3], sku=p["SKU"], line=p["LINE"], sup=sup_by_id[p["SUP"]][1], days=random.randint(20, 50), cust=cust[1], mood=random.choice(MOODS))
    if cust[0] == "C-1004":
        text += " Keystone is a contracted fleet account - penalty clause applies below 95%."
    notes.append([f"CASE-{i:04d}", order_cust[ln[1]], ln[1], p["SKU"], order_date[ln[1]], reason, "High" if cust[5] else random.choice(["Medium", "Low"]), text])
write("SHORT_SHIP_CASE_NOTES", ["CASE_ID", "CUSTOMER_ID", "ORDER_ID", "SKU", "CASE_DATE", "REASON_CODE", "PRIORITY", "CASE_NOTE"], notes)

# ---------------------------------------------------------------- unstructured: supplier delay reports
rep = []
dly = [p for p in pos if p[9] in ("Delayed",) or (p[5] and p[5] > p[4])]
for i, p in enumerate(sorted(random.sample(dly, min(25, len(dly))), key=lambda r: r[4]), 1):
    s = sup_by_id[p[1]]
    cause = random.choice(["port congestion at Nhava Sheva", "a raw steel allocation shortfall", "a forging press breakdown", "container rollover at Shanghai", "a failed first-article inspection on heat treatment", "monsoon-related trucking disruption"]) if s[2] != "Taiwan" else random.choice(["a resin supplier shortage", "a typhoon closing the Port of Taichung"])
    rep.append([f"SDR-{i:03d}", p[1], p[0], p[2], p[4], p[5] or "", f"{s[1]} reported that {p[0]} for {p[2]} ({p[6]} units) is delayed due to {cause}. "
        f"Original promise date was {p[4]}. Supplier proposes partial shipment of {int(p[6] * random.uniform(0.3, 0.6))} units by air at shared cost. "
        f"Mevotech sourcing requested a recovery plan and weekly updates. Risk to fill rate is {'HIGH - SKU below safety stock' if p[1] == 'S-05' else random.choice(['MEDIUM', 'LOW'])}."])
write("SUPPLIER_DELAY_REPORTS", ["REPORT_ID", "SUPPLIER_ID", "PO_ID", "SKU", "PROMISED_DATE", "RECEIVED_DATE", "REPORT_TEXT"], rep)
