import os
import requests
import pandas as pd
from etl_scripts import config

QUARTERS = {1: (1, 3), 2: (4, 6), 3: (7, 9), 4: (10, 12)}

headers = {"X-App-Token": config.APP_TOKEN} if config.APP_TOKEN else {}
os.makedirs(config.RAW_DIR, exist_ok=True)
os.makedirs(config.PROCESSED_DIR, exist_ok=True)

all_quarters = []

for q, (first_month, last_month) in QUARTERS.items():
    rows = []
    offset = 0

    # Pagination: ζητάμε σελίδες μέχρι να τελειώσουν ή να φτάσουμε το όριο
    while len(rows) < config.MAX_ROWS_PER_QUARTER:
        params = {
            "$where": f"calendar_year={config.YEAR} AND cal_month_num between {first_month} and {last_month}",
            "$order": ":id",
            "$limit": config.PAGE_SIZE,
            "$offset": offset,
        }
        response = requests.get(config.API_URL, headers=headers, params=params, timeout=60)
        response.raise_for_status()
        page = response.json()

        if not page:
            break
        rows.extend(page)
        offset += config.PAGE_SIZE

    # Ένα αρχείο ανά τρίμηνο
    df = pd.DataFrame(rows)
    df.to_csv(f"{config.RAW_DIR}/sales_{config.YEAR}_Q{q}.csv", index=False)
    print(f"Q{q}: {len(df)} rows saved")
    all_quarters.append(df)

# Union όλων των τριμήνων σε ένα DataFrame
combined = pd.concat(all_quarters, ignore_index=True)
combined.to_csv(f"{config.PROCESSED_DIR}/sales_combined.csv", index=False)
print(f"Combined: {len(combined)} rows")