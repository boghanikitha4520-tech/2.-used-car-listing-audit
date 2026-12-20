# Used Car Listing Audit · Beginner Python project

A local dashboard for a messy CSV of used-car listings. Input → clean or reject → compare asking prices → export the clean view. No prediction and no actual sale data. Both supplied datasets are fictional.

## Run it on Windows

Keep your earlier car project folder as-is. Extract this ZIP into its own folder. In VS Code, use File → Open Folder to open the folder with app.py. Then open Terminal → New Terminal. Paste each line in the terminal, one at a time, and press Enter after each:

    python --version
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false

Use Python 3.12, the version installed in the earlier session. The first package installation needs internet. The app can run offline afterwards, without an account, API key or ChatGPT Plus. The address flag keeps the app on your own computer, and the last flag turns off Streamlit usage statistics for that run. Leave the terminal open. If the browser does not open, copy the displayed Local URL into Brave or Edge. If the old app is still running, stop it with Ctrl+C in its terminal first; this does not delete any files.

Later, only the last command is needed to reopen it. Ctrl+C stops it. If a command says app.py can't be found, type dir in the terminal; you should see app.py and requirements.txt. If a Python command isn't recognized, reopen VS Code and check python --version. No need to paste app.py into the terminal.

## Try it before reading the code

- Built-in example: **8 raw, 4 clean, 4 rejected**. Rejections: one duplicate, one missing price, one invalid year, one price outside the demo range.
- Filter to SWIFT: **2 shown** and **₹5 lakh median**. Clearing the filter gives **4 shown**, not eight: filtering doesn't bring rejected listings back.
- Upload practice_listings.csv: **7 raw, 2 clean, 5 rejected**. Two versions of ID P2 disagree, so both are set aside; one extra P1 copy is rejected; one listing has an empty price, and one has a nonnumeric price. The two clean prices are ₹4.5 lakh and ₹8 lakh, so the unfiltered median is ₹6.25 lakh.
- Download current clean rows: output is model-filtered, has no rejected rows, and keeps the same column names.

## Explain the code, one piece at a time

1. read_listings() reads CSV headers and rows. A header is the first row containing the column names. Keep these four: listing_id, model, year, price_inr. Other columns are ignored. Double quotes are needed around a CSV value containing commas.
2. audit_listings() uses a loop: look at one row at a time. Strip spaces around text, uppercase the model, check year and parse an INR price. We keep the first failing reason, not every possible failing rule.
3. Follow **C5**. It has a model and a valid year, but there is no price. The condition not price_text is true. The row is appended to rejected with “Price missing.” continue skips the remaining work for that row. We don't invent a ₹0 price.
4. Follow **C2**. The name and price are normalized first. Its key is the tuple (listing ID, model, year, price). A set named seen remembers keys already encountered. An identical normalized key is a duplicate. Two remaining rows with the same ID but different values are conflicting; remove both rather than guess a winner.
5. A DataFrame is a table. main() gets two: clean and rejected. It shows all rejected rows separately. Filter selection makes view, a smaller clean table. Clearing the filter restores all clean rows, not the raw ones. len(view) counts how many rows to show in the heading.
6. groupby puts rows for the same model together. size measures the number of listings and median takes the middle price (or averages the two middle prices). Asking prices are not sale prices. No AI model here.
7. The export uses just view. Untrusted text starting with formula characters is prefixed with an apostrophe in the download so a spreadsheet won't treat it as a formula; the on-screen table stays unchanged.

## Interview practice and your own change

- What problem does it solve? It takes a used-car CSV, labels bad records, and lets people compare asking prices without counting the same ad twice.
- Why median? One unusually expensive ad can pull the mean up; the median resists an extreme price. Show the row count because a median from two listings is not strong evidence.
- Why not fill missing prices? That would invent data and could change the results. The separate rejection table tells a user what to fix.
- Duplicate versus conflict? Matching normalized fields for the same ID are one listing; mismatching valid rows with the same ID are unresolved.
- What are the limitations? Fictional samples, only simple INR formats and demo ranges, one reason per rejected row, asking rather than selling prices, no market-level conclusions.
- What did you personally do? Say what you actually ran, checked and changed. The starter is AI-assisted; don't claim independent authorship or a real deployment.

**Try one small edit:** Find the “Clean listings” heading in app.py. Change the word “shown” to “visible” while keeping {len(view)} the same. Save and rerun. Predict what SWIFT will show before you check. Then write one sentence explaining why clearing the filter shows four, not eight. For a more meaningful next edit, add a row to a copy of the practice CSV, predict its rejection reason and verify it. Keep private data out of public demos.

After you understand and verify it, a possible CV bullet is: “Tested and customized an AI-assisted Python dashboard that validates used-car listing CSVs, explains rejected rows, and compares median asking prices by model.”

Run automated checks, if you want to verify more deeply, in a second terminal:

    .\.venv\Scripts\python.exe -m unittest -v test_app
