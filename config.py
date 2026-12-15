from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()
PIXABAY_API_KEY: str = os.getenv("PIXABAY_API_KEY", "").strip()
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()
TTS_VOICE: str = os.getenv("TTS_VOICE", "en-IN-NeerjaNeural").strip()

WORK_DIR: Path = BASE_DIR / "outputs"
WORK_DIR.mkdir(parents=True, exist_ok=True)
