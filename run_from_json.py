import json
import time
import subprocess
import sys

JSON_FILE = "calls.json"
DELAY_SECONDS = 38   # fixed 38-second gap between calls

def run_call(entry):
    cmd = [
        "python", "main.py", "--single",
        "--phone", entry["phone"],
        "--name", entry["name"],
        "--gender", entry["gender"],
        "--emi_amount", entry["emi_amount"],
        "--loan_amt", entry["loan_amt"],
        "--disb_date", entry["disb_date"],
        "--due_date", entry["due_date"],
        "--last_emi", entry["last_emi"]
    ]

    print("\n========================================")
    print(f"📞 Triggering call for {entry['name']} → {entry['phone']}")
    print("========================================")

    subprocess.run(cmd)

    print(f"✅ Completed: {entry['name']}")
    print(f"⏳ Waiting {DELAY_SECONDS} seconds before next call...")
    time.sleep(DELAY_SECONDS)

def main():
    try:
        with open(JSON_FILE, "r") as f:
            calls = json.load(f)
    except Exception as e:
        print(f"❌ Error reading JSON: {e}")
        sys.exit(1)

    print(f"✅ Loaded {len(calls)} call(s) from {JSON_FILE}\n")

    for entry in calls:
        run_call(entry)

    print("\n✅✅ All calls completed successfully!")

if __name__ == "__main__":
    main()
