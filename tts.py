from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path
import edge_tts
from omnimedia import config


@dataclass
class NarrationResult:
    audio_path: Path
    duration_sec: float


async def _synthesize_async(text: str, out_path: Path, voice: str, rate: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(out_path))


def _get_media_duration_sec(media_path: Path) -> float:
    import subprocess

    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return max(0.5, float(res.stdout.strip()))


def synthesize_narration(
    text: str,
    out_path: Path,
    voice: str | None = None,
    rate: str = "+0%",
) -> NarrationResult:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    chosen_voice = voice or config.TTS_VOICE

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        import concurrent.futures

        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(asyncio.run, _synthesize_async(text, out_path, chosen_voice, rate)).result()
    else:
        asyncio.run(_synthesize_async(text, out_path, chosen_voice, rate))

    duration = _get_media_duration_sec(out_path)
    return NarrationResult(audio_path=out_path, duration_sec=duration)
