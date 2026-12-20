"""Local dashboard. To see the cleaning rules, start at audit_listings()."""
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
from io import StringIO
import re

import pandas as pd
import streamlit as st

COLUMNS = ["listing_id", "model", "year", "price_inr"]
MIN_PRICE, MAX_PRICE = 50_000, 5_000_000
MAX_ROWS = 25_000
PRICE_FORMAT = re.compile(
    r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3})(?:\.[0-9]{1,2})?"
)
DEMO = """listing_id,model,year,price_inr
C1, Swift ,2018,"₹4,50,000"
C2,SWIFT,2020,550000
C3,i20,2019,600000
C4,I20,2021,800000
C2, swift ,2020,550000
C5,Swift,2022,
C6,i20,2099,525000
C7,Swift,2016,10
"""


def read_listings(text):
    """Read a small, comma-separated UTF-8 file without guessing its layout."""
    reader = csv.reader(StringIO(text.lstrip("\ufeff")), strict=True)
    header = [value.strip().lower() for value in next(reader, [])]
    if len(set(header)) != len(header):
        raise ValueError("Column names must be unique.")
    missing = set(COLUMNS) - set(header)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
    rows = []
    for values in reader:
        if not values:
            continue
        if len(rows) >= MAX_ROWS:
            raise ValueError("Use a CSV with no more than 25,000 data rows.")
        if len(values) != len(header):
            raise ValueError(f"CSV line {reader.line_num} has the wrong number of fields.")
        row = dict(zip(header, values))
        rows.append({name: row[name] for name in COLUMNS})
    return rows


def audit_listings(rows):
    """Return normalized clean listings and one reason per rejected row."""
    rejected, candidates = [], []
    seen = set()
    for number, original in enumerate(rows, 1):
        listing_id, model, year_text, price_text = [original[c].strip() for c in COLUMNS]
        model = model.upper()
        amount = price_text.removeprefix("₹").strip()
        reason = ""
        if not listing_id:
            reason = "Listing ID missing"
        elif not model:
            reason = "Model missing"
        elif not re.fullmatch(r"[0-9]{4}", year_text):
            reason = "Year missing or invalid"
        elif not 1990 <= int(year_text) <= date.today().year:
            reason = "Year outside demo range"
        elif not price_text:
            reason = "Price missing"
        elif not PRICE_FORMAT.fullmatch(amount):
            reason = "Price is not a supported INR amount"
        else:
            price = Decimal(amount.replace(",", ""))
            if not MIN_PRICE <= price <= MAX_PRICE:
                reason = "Price outside demo range"

        if reason:
            rejected.append((number, original, reason))
            continue

        key = (listing_id, model, int(year_text), price)
        if key in seen:
            rejected.append((number, original, "Duplicate listing"))
        else:
            seen.add(key)
            candidates.append((number, original, key))

    id_counts = Counter(key[0] for _, _, key in candidates)
    clean = []
    for number, original, key in candidates:
        if id_counts[key[0]] > 1:
            rejected.append((number, original, "Conflicting details for this listing ID"))
        else:
            listing_id, model, year, price = key
            clean.append((listing_id, model, year, float(price)))

    rejected.sort(key=lambda row: row[0])
    rejected_rows = [{"data_row": n, **original, "reason": reason}
                     for n, original, reason in rejected]
    return pd.DataFrame(clean, columns=COLUMNS), pd.DataFrame(
        rejected_rows, columns=["data_row", *COLUMNS, "reason"]
    )


def safe_spreadsheet_text(value):
    """Prevent exported text values from being interpreted as formulas."""
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def main():
    st.set_page_config(page_title="Used Car Listing Audit", page_icon="🚗")
    st.title("Used Car Listing Audit")
    st.caption("Check a listings file, inspect rejected rows and compare asking prices.")
    st.code(",".join(COLUMNS), language="text")
    upload = st.file_uploader("Upload a UTF-8 CSV, or leave empty to use the fictional demo",
                              type=["csv"])
    try:
        if upload is not None and upload.size > 5_000_000:
            raise ValueError("Choose a CSV no larger than 5 MB.")
        text = DEMO if upload is None else upload.getvalue().decode("utf-8-sig")
        rows = read_listings(text)
        clean, rejected = audit_listings(rows)
    except (ValueError, csv.Error) as error:
        st.error(f"Couldn't read this CSV: {error}")
        return

    st.caption("Source: fictional demo" if upload is None else "Source: uploaded file")
    raw_box, clean_box, rejected_box = st.columns(3)
    raw_box.metric("Raw rows", len(rows))
    clean_box.metric("Clean rows", len(clean))
    rejected_box.metric("Rejected rows", len(rejected))
    st.caption(
        f"Demo checks: year 1990–{date.today().year}, price ₹50,000–₹50,00,000. "
        "These are example validation rules, not market rules."
    )

    with st.expander("See rejected rows and reasons", expanded=bool(len(rejected))):
        if rejected.empty:
            st.write("No rows rejected.")
        else:
            st.dataframe(rejected, hide_index=True)
            st.caption("Data row 1 means the first listing, not the header. One reason per row.")

    if clean.empty:
        st.warning("No rows passed the checks.")
        return
    models = st.multiselect("Filter by model (empty = all)", sorted(clean["model"].unique()))
    view = clean[clean["model"].isin(models)] if models else clean
    st.metric("Median asking price", f"₹{view['price_inr'].median():,.0f}")
    summary = view.groupby("model")["price_inr"].agg(listings="size", median_inr="median")
    st.subheader("Median asking price by model")
    st.bar_chart(summary["median_inr"], x_label="Car model", y_label="Median asking price (₹)")
    st.dataframe(summary)
    st.subheader(f"Clean listings ({len(view)} shown)")
    st.dataframe(view, hide_index=True)
    export = view.copy()
    for column in ("listing_id", "model"):
        export[column] = export[column].map(safe_spreadsheet_text)
    st.download_button("Download current clean rows", export.to_csv(index=False),
                       "clean_listings.csv", "text/csv")


if __name__ == "__main__":
    main()
