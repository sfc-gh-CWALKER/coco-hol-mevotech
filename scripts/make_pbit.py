"""Build a sample Power BI template (.pbit) for the Mevotech HOL.

The template has no data. Its model points at MEVO_HOL Gold/Silver tables through the
Snowflake connector, so Semantic View Autopilot can map it onto the lab tables.

Run: python3 scripts/make_pbit.py  ->  workshop_guide/data/Mevotech_Fill_Rate.pbit
"""
import json
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "workshop_guide" / "data" / "Mevotech_Fill_Rate.pbit"
HOST = "YOUR_ACCOUNT.snowflakecomputing.com"
WAREHOUSE = "MEVO_WH"

TABLES = {
    ("GOLD", "FACT_ORDER_LINE_FILL"): [
        ("LINE_ID", "string"), ("ORDER_ID", "string"), ("ORDER_DATE", "dateTime"), ("ORDER_MONTH", "dateTime"),
        ("CUSTOMER_ID", "string"), ("SKU", "string"), ("WAREHOUSE_ID", "string"), ("ORDER_TYPE", "string"),
        ("ORDERED_QTY", "int64"), ("SHIPPED_QTY", "int64"), ("SHORT_QTY", "int64"),
        ("UNIT_PRICE", "decimal"), ("UNIT_COST", "decimal"), ("ORDERED_VALUE", "decimal"),
        ("SHIPPED_REVENUE", "decimal"), ("SHORT_VALUE", "decimal"), ("GROSS_MARGIN", "decimal"),
        ("IS_SAME_DAY_SHIP", "boolean"), ("IS_FULL_SHIP", "boolean"), ("SHORT_SHIP_REASON", "string"),
    ],
    ("GOLD", "CUSTOMER_MONTHLY_FILL"): [
        ("CUSTOMER_ID", "string"), ("ORDER_MONTH", "dateTime"), ("TOTAL_ORDERED_QTY", "int64"),
        ("TOTAL_SHIPPED_QTY", "int64"), ("TOTAL_SHIPPED_VALUE", "decimal"), ("FILL_RATE", "double"),
        ("CONTRACT_FILL_RATE_TARGET", "double"), ("IS_CONTRACTED", "boolean"), ("IS_BELOW_TARGET", "boolean"),
        ("UNITS_BELOW_TARGET", "int64"), ("PENALTY_EXPOSURE", "decimal"),
    ],
    ("SILVER", "DIM_CUSTOMER"): [
        ("CUSTOMER_ID", "string"), ("CUSTOMER_NAME", "string"), ("CHANNEL", "string"), ("COUNTRY", "string"),
        ("REGION", "string"), ("IS_CONTRACTED", "boolean"), ("CONTRACT_FILL_RATE_TARGET", "double"),
        ("PENALTY_RATE_PCT", "double"), ("ACCOUNT_MANAGER", "string"),
    ],
    ("SILVER", "DIM_PRODUCT"): [
        ("SKU", "string"), ("PRODUCT_LINE", "string"), ("BRAND", "string"), ("PRODUCT_DESCRIPTION", "string"),
        ("VEHICLE_SEGMENT", "string"), ("LIST_PRICE", "decimal"), ("SUPPLIER_NAME", "string"),
        ("SUPPLIER_COUNTRY", "string"),
    ],
}

F, C = "FACT_ORDER_LINE_FILL", "CUSTOMER_MONTHLY_FILL"
MEASURES = {
    F: [
        ("Fill Rate", f"DIVIDE(SUM({F}[SHIPPED_QTY]), SUM({F}[ORDERED_QTY]))", "0.0%",
         "Units shipped / units ordered on shipped lines. Company target is 94%."),
        ("Total Sales", f"SUM({F}[SHIPPED_REVENUE])", "\\$#,0", "Shipped revenue."),
        ("Lost Sales", f"SUM({F}[SHORT_VALUE])", "\\$#,0", "Value of units ordered but not shipped."),
        ("Short Shipped Units", f"SUM({F}[SHORT_QTY])", "#,0", "Units ordered but not shipped."),
        ("Gross Margin %", f"DIVIDE(SUM({F}[GROSS_MARGIN]), SUM({F}[SHIPPED_REVENUE]))", "0.0%",
         "Gross margin as a share of shipped revenue."),
        ("Fill Rate Gap to Target", "[Fill Rate] - 0.94", "0.0%",
         "Fill rate minus the 94% company target. Negative means below target."),
        ("Order Count", f"DISTINCTCOUNT({F}[ORDER_ID])", "#,0", "Number of distinct orders."),
        # Time intelligence has no SQL equivalent: Autopilot lists this one as not converted (teaching moment).
        ("Sales YTD", f"TOTALYTD(SUM({F}[SHIPPED_REVENUE]), {F}[ORDER_DATE])", "\\$#,0",
         "Year-to-date shipped revenue (DAX time intelligence)."),
    ],
    C: [
        ("Penalty Exposure", f"SUM({C}[PENALTY_EXPOSURE])", "\\$#,0",
         "Contract credits owed when a contracted customer is below its fill-rate target."),
        ("Customers Below Target", f"CALCULATE(DISTINCTCOUNT({C}[CUSTOMER_ID]), {C}[IS_BELOW_TARGET] = TRUE())",
         "#,0", "Contracted customers below their contract target."),
    ],
}

RELATIONSHIPS = [
    (F, "CUSTOMER_ID", "DIM_CUSTOMER", "CUSTOMER_ID"),
    (F, "SKU", "DIM_PRODUCT", "SKU"),
    (C, "CUSTOMER_ID", "DIM_CUSTOMER", "CUSTOMER_ID"),
]


def m_source(schema: str, table: str) -> list[str]:
    return [
        "let",
        f'    Source = Snowflake.Databases("{HOST}", "{WAREHOUSE}"),',
        '    MEVO_HOL_Database = Source{[Name="MEVO_HOL",Kind="Database"]}[Data],',
        f'    {schema}_Schema = MEVO_HOL_Database{{[Name="{schema}",Kind="Schema"]}}[Data],',
        f'    {table}_Table = {schema}_Schema{{[Name="{table}",Kind="Table"]}}[Data]',
        "in",
        f"    {table}_Table",
    ]


def model() -> dict:
    tables = []
    for (schema, name), cols in TABLES.items():
        t = {
            "name": name,
            "columns": [
                {"name": c, "dataType": dt, "sourceColumn": c,
                 "summarizeBy": "sum" if dt in ("int64", "decimal") and not c.endswith("_ID") else "none"}
                for c, dt in cols
            ],
            "partitions": [{"name": f"{name}-partition", "mode": "import",
                            "source": {"type": "m", "expression": m_source(schema, name)}}],
        }
        if name in MEASURES:
            t["measures"] = [{"name": n, "expression": e, "formatString": fmt, "description": d}
                             for n, e, fmt, d in MEASURES[name]]
        tables.append(t)
    return {
        "name": "Mevotech Fill Rate",
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": tables,
            "relationships": [
                {"name": f"rel_{i}", "fromTable": ft, "fromColumn": fc, "toTable": tt, "toColumn": tc}
                for i, (ft, fc, tt, tc) in enumerate(RELATIONSHIPS, 1)
            ],
            "annotations": [{"name": "PBIDesktopVersion", "value": "2.130.0"}],
        },
    }


def utf16(s: str) -> bytes:
    return s.encode("utf-16-le")


CONTENT_TYPES = ('<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="json" ContentType="" /><Override PartName="/Version" ContentType="" />'
                 '<Override PartName="/DataModelSchema" ContentType="" /><Override PartName="/DiagramLayout" ContentType="" />'
                 '<Override PartName="/Report/Layout" ContentType="" /><Override PartName="/Settings" ContentType="" />'
                 '<Override PartName="/Metadata" ContentType="" /></Types>')

REPORT_LAYOUT = {"id": 0, "sections": [{"name": "ReportSection", "displayName": "Fill Rate", "ordinal": 0,
                                        "visualContainers": [], "width": 1280, "height": 720}],
                 "config": json.dumps({"version": "5.43"}), "layoutOptimization": 0}


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("Version", utf16("1.28"))
        z.writestr("DataModelSchema", utf16(json.dumps(model(), indent=2)))
        z.writestr("DiagramLayout", utf16(json.dumps({"version": "1.1.0", "diagrams": []})))
        z.writestr("Report/Layout", utf16(json.dumps(REPORT_LAYOUT)))
        z.writestr("Settings", utf16(json.dumps({"Version": 4, "ReportSettings": {}, "QueriesSettings": {}})))
        z.writestr("Metadata", utf16(json.dumps({"Version": 5, "AutoCreatedRelationships": [], "CreatedFrom": "Cloud"})))
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
