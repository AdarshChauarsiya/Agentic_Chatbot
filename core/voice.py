"""Sarvam AI voice: speech-to-text (any Indian language → English) and text-to-speech."""
from __future__ import annotations

import base64
import re
from typing import Optional, Tuple

import requests

STT_URL = "https://api.sarvam.ai/speech-to-text-translate"
TTS_URL = "https://api.sarvam.ai/text-to-speech"


def speech_to_text(api_key: str, audio_bytes: bytes, filename: str = "audio.wav") -> Tuple[str, str]:
    """Returns (transcript, error)."""
    try:
        resp = requests.post(
            STT_URL,
            headers={"api-subscription-key": api_key},
            files={"file": (filename, audio_bytes, "audio/wav")},
            timeout=60,
        )
        resp.raise_for_status()
        return resp.json().get("transcript", "").strip(), ""
    except Exception as e:
        return "", f"Speech-to-text failed: {e}"


def _plain(text: str) -> str:
    """Strip markdown so the voice doesn't read symbols aloud."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[*_`#>|]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def text_to_speech(api_key: str, text: str, speaker: str = "anushka",
                   language: str = "en-IN") -> Tuple[Optional[bytes], str]:
    """Returns (wav_bytes, error)."""
    try:
        resp = requests.post(
            TTS_URL,
            headers={"api-subscription-key": api_key, "Content-Type": "application/json"},
            json={"text": _plain(text)[:1500], "target_language_code": language,
                  "speaker": speaker, "model": "bulbul:v2", "pace": 1.0},
            timeout=60,
        )
        resp.raise_for_status()
        return base64.b64decode(resp.json()["audios"][0]), ""
    except Exception as e:
        return None, f"Text-to-speech failed: {e}"
