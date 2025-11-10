import os, csv, time
from typing import Dict
from config import OUT_CSV

def write_result_row(row: Dict):
    """Append a result row to results.csv with a small retry in case file is open."""
    file_exists = os.path.exists(OUT_CSV)
    for attempt in range(3):
        try:
            with open(OUT_CSV, 'a', newline='', encoding='utf-8') as fh:
                writer = csv.DictWriter(fh, fieldnames=list(row.keys()))
                if not file_exists:
                    writer.writeheader()
                writer.writerow(row)
            return True
        except PermissionError as e:
            print(f"⚠️ Permission error writing to {OUT_CSV}, retrying in 3s... ({e})")
            time.sleep(3)
    print("❌ Failed to write results after multiple attempts. Close the CSV and try again.")
    return False
