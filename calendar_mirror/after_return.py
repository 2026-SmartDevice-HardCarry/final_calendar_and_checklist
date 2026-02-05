import os
import sys

from calendar_core import (
    get_todays_events,
    format_event_line,
    append_outcome_log,
    summarize_failures,
    FAIL_REASONS,
    today_kst,
    now_kst,
)
from tts_core import speak


def choose_action_for_event(e):
    print(f"\n선택: {format_event_line(e)}")
    print("  [1] 완료")
    print("  [2] 실패")
    print("  [Enter] 건너뛰기")
    choice = input("> ").strip()
    if choice == "":
        return None
    if choice not in ("1", "2"):
        print("잘못된 입력이라 건너뛰어요.")
        return None

    completed = (choice == "1")
    reason = None

    if not completed:
        print("\n실패 원인을 선택하세요:")
        for i, r in enumerate(FAIL_REASONS, start=1):
            print(f"  [{i}] {r}")
        sel = input("> ").strip()
        if sel.isdigit() and 1 <= int(sel) <= len(FAIL_REASONS):
            reason = FAIL_REASONS[int(sel) - 1]
            if reason.startswith("기타"):
                reason = input("직접 입력: ").strip() or "기타"
        else:
            reason = "알 수 없음"

    return {
        "task_id": e["task_id"],
        "task_title": e["title"],
        "date": today_kst().isoformat(),
        "completed": completed,
        "reason": reason,
        "timestamp": now_kst().isoformat(),
        "source": e["source"],
    }


def main():
    ics_url = os.environ.get("SMARTMIRROR_ICS_URL", "").strip()
    if not ics_url:
        print("환경변수 SMARTMIRROR_ICS_URL이 비어있어요.")
        sys.exit(1)

    events = get_todays_events(ics_url)

    print("[귀가 후 모드]")
    if not events:
        print("오늘 일정이 없어요. 기록할 항목도 없어요.")
    else:
        print("\n[오늘 일정]")
        for i, e in enumerate(events, start=1):
            print(f"{i}. {format_event_line(e)}")

        print("\n--- 수행 여부 체크 ---")
        for e in events:
            rec = choose_action_for_event(e)
            if rec:
                append_outcome_log(rec)
                print("저장 완료 ✅")

    insight = summarize_failures(days=7)
    print("\n--- 실패 원인 추적기(최근 7일) ---")
    print(insight)

    # (선택) 귀가 후에도 말해주고 싶으면 켜기
    # export SMARTMIRROR_SPEAK_INSIGHT=1
    if os.environ.get("SMARTMIRROR_SPEAK_INSIGHT", "0").strip() in ("1", "true", "True"):
        speak(insight)


if __name__ == "__main__":
    main()