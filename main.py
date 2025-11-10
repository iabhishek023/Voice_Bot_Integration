import argparse, csv, time
from api.voicebot_api import check_health
from core.call_runner import run_single_call
from config import SECONDS_BETWEEN_CALLS

def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--single', action='store_true', help='Trigger a single call')
    group.add_argument('--batch', metavar='CSV', help='Trigger calls from CSV (see README for headers)')

    parser.add_argument('--phone')
    parser.add_argument('--name')
    parser.add_argument('--gender', choices=['M','F'], default='M')
    parser.add_argument('--emi_amount')
    parser.add_argument('--loan_amt')
    parser.add_argument('--product', default='EMI')
    parser.add_argument('--disb_date', default='')
    parser.add_argument('--due_date', default='')
    parser.add_argument('--last_emi', choices=['Y','N'], default='Y')

    args = parser.parse_args()

    # Health check once at start
    try:
        h = check_health()
        print(f"🩺 Health OK - status={h.get('status')} | version={h.get('version','N/A')}")
    except Exception as e:
        print(f"❌ VoiceBot health check failed: {e}")
        return

    if args.single:
        if not args.phone or not args.name:
            print('For --single provide --phone and --name')
            return
        payload = {
            'phone_number': args.phone,
            'gender': args.gender,
            'customer_name': args.name,
            'product': args.product,
            'emi_amount': args.emi_amount or '',
            'loan_amt': args.loan_amt or '',
            'disb_date': args.disb_date or '',
            'due_date': args.due_date or '',
            'last_emi': args.last_emi
        }
        run_single_call(payload, save_csv=True, wait_for_completion=True, verbose=True)
    else:
        # CSV batch
        with open(args.batch, newline='', encoding='utf-8') as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
        total = len(rows)
        print(f"Loaded {total} rows. Rate: one call every {SECONDS_BETWEEN_CALLS:.1f}s.")
        for idx, row in enumerate(rows, start=1):
            print(f"==> {idx}/{total} Calling {row.get('phone_number') or row.get('phone')}")
            run_single_call(row, save_csv=True, wait_for_completion=True, verbose=True)
            if idx < total:
                time.sleep(SECONDS_BETWEEN_CALLS)

if __name__ == '__main__':
    main()
