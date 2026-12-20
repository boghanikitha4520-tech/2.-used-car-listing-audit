# Used Car Listing Audit

A Python dashboard that cleans used-car listing CSVs, shows why rows were rejected, and compares median asking prices by car model.

## Features
- Flags missing or invalid values, duplicate listings, and conflicting listing IDs.
- Shows raw, clean, and rejected row counts with rejection reasons.
- Filters listings by model and exports the filtered clean data as a CSV.

## Run locally on Windows
With Python 3.12, open a terminal in the project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

## Demo data
The built-in sample and `practice_listings.csv` are fictional. The dashboard compares advertised asking prices; it does not predict market values or report actual sale prices.
