import os
import sys

from calendar_core import get_todays_events, brief_today_summary
from tts_core import speak


def main():
    ics_url = os.environ.get("SMARTMIRROR_ICS_URL", "").strip()
    if not ics_url:
        print("환경변수 SMARTMIRROR_ICS_URL이 비어있어요.")
        sys.exit(1)

    events = get_todays_events(ics_url)
    summary = brief_today_summary(events)

    print("[외출 전 모드]")
    print(summary)

    # Speak the summary
    speak(summary)


if __name__ == "__main__":
    main()