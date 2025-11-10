from pathlib import Path
from datetime import timedelta

# === API Base & Paths ===
BASE_URL = "https://test.voicebot.vihmessenger.com"
HEALTH_PATH = "/health"
SINGLE_CALL_PATH = "/single-call"
CALL_DETAILS_PATH = "/call/details/{callId}"

# === Rates & Timing ===
RATE_LIMIT_CALLS_PER_MIN = 10          # execute call
SECONDS_BETWEEN_CALLS = 60.0 / RATE_LIMIT_CALLS_PER_MIN
POLL_INTERVAL_SECONDS = 4              # per your requirement
INITIAL_WAIT_SECONDS = 10              # give backend time to stitch call
CALL_COMPLETION_TIMEOUT = 5 * 60       # 5 minutes

# === Storage ===
OUT_CSV = "results_module.csv"                # keep in project root (as requested)
AUDIO_DIR = Path("logs/audio")
TRANSCRIPT_DIR = Path("logs/transcripts")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
TRANSCRIPT_DIR.mkdir(parents=True, exist_ok=True)
