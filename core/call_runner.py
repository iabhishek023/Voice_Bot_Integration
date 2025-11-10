import json, time
from datetime import datetime, UTC

from config import (
    POLL_INTERVAL_SECONDS,
    INITIAL_WAIT_SECONDS,
    CALL_COMPLETION_TIMEOUT,
)
from api.voicebot_api import trigger_call, get_call_details
from utils.csv_writer import write_result_row
from utils.future_media_hooks import handle_media

def run_single_call(payload: dict, save_csv: bool=True, wait_for_completion: bool=True, verbose: bool=True):
    """Exact high-speed flow from your working single-file version, modularized."""
    started_at = datetime.now(UTC).isoformat()

    # Prepare row that we will append/update
    result = {
        'timestamp': started_at,
        'phone': payload.get('phone_number') or payload.get('phone') or '',
        'payload': json.dumps(payload, ensure_ascii=False),
        'callId': None,
        'status': 'error',
        'ended_at': '',
        'end_reason': '',
        'audio_path': '',
        'transcript_path': '',
        'hinglish_detected': '',
        'hinglish_evidence': '',
        'error': ''
    }

    # 1) Trigger the call
    try:
        call_id, resp = trigger_call(payload)
        result['callId'] = call_id
        result['status'] = 'triggered'
        if verbose:
            print(f"📞 Call triggered for {result['phone']} (callId: {call_id})")
    except Exception as e:
        result['error'] = f'trigger_error: {e}'
        if save_csv:
            write_result_row(result)
        return result

    if not wait_for_completion:
        write_result_row(result)
        return result

    # 2) Let the backend wire the session
    if verbose:
        print('⏳ Waiting for call to stitch and summaries to become available...')
    time.sleep(INITIAL_WAIT_SECONDS)

    # 3) Poll until ended and summaries are ready
    start = time.time()
    details = None
    try:
        while True:
            details = get_call_details(call_id)

            # Some providers may occasionally return non-JSON text. Just wait and retry.
            if not isinstance(details, dict):
                if verbose:
                    print(f"[{call_id}] Unexpected details (non-JSON). Retrying in 5s...")
                time.sleep(5)
                continue

            ended = details.get('ended') or details.get('isEnded') or details.get('status') == 'ended'
            short_sum = details.get('shortSummary')
            full_sum  = details.get('summary')

            if ended and short_sum and full_sum:
                result['status'] = 'completed'
                result['ended_at'] = datetime.now(UTC).isoformat()
                result['end_reason'] = details.get('endReason') or details.get('reason') or details.get('status') or ''
                break

            if ended and (not short_sum or not full_sum):
                if verbose:
                    print(f"[{call_id}] Call ended but summaries not ready. Retrying in 5s...")
                time.sleep(5)
                continue

            if time.time() - start > CALL_COMPLETION_TIMEOUT:
                raise TimeoutError('call completion timeout')

            time.sleep(POLL_INTERVAL_SECONDS)

    except Exception as e:
        result['error'] = f'poll_error: {e}'
        result['status'] = 'error'
        result['details_json'] = json.dumps(details if details else {}, ensure_ascii=False)
        write_result_row(result)
        return result

    # 4) Save final details and print summary
    result['details_json'] = json.dumps(details, ensure_ascii=False)
    dur = details.get('billedDuration')
    summary = details.get('shortSummary') or details.get('summary')
    if verbose:
        print(f"🟩 Call completed: Duration {dur} | Summary: {summary}")

    # (No-Op now; future: download audio+transcripts here)
    #handle_media(details, call_id)

    # 5) Finalize
    result['status'] = 'ok'
    write_result_row(result)
    return result
