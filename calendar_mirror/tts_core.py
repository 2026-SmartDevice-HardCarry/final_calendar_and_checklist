import os
import shutil
import subprocess


def speak(text: str) -> None:
    """
    Low-load TTS.
    - Raspberry Pi: prefer espeak-ng (very light)
    - If not available: just print text (no crash)
    """
    text = (text or "").strip()
    if not text:
        return

    # Optional toggle to disable TTS
    if os.environ.get("SMARTMIRROR_TTS", "1").strip() in ("0", "false", "False"):
        print(f"[TTS disabled] {text}")
        return

    # Prefer espeak-ng / espeak
    for cmd in ("espeak-ng", "espeak"):
        if shutil.which(cmd):
            try:
                # -s speed, -p pitch; keep defaults mild
                subprocess.run([cmd, "-s", "165", "-p", "50", text], check=False)
                return
            except Exception:
                pass

    # Fallback: no TTS engine
    print(f"[TTS unavailable] {text}")