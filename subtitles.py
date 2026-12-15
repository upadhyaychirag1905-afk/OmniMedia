from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class SubtitleEntry:
    index: int
    start_sec: float
    end_sec: float
    text: str


def format_srt_timestamp(seconds: float) -> str:
    total_ms = max(0, int(round(seconds * 1000)))
    hours = total_ms // 3_600_000
    rem = total_ms % 3_600_000
    minutes = rem // 60_000
    rem %= 60_000
    secs = rem // 1000
    millis = rem % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_srt(entries: list[SubtitleEntry], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    blocks: list[str] = []
    for entry in entries:
        start = format_srt_timestamp(entry.start_sec)
        end = format_srt_timestamp(entry.end_sec)
        blocks.append(f"{entry.index}\n{start} --> {end}\n{entry.text.strip()}\n")

    out_path.write_text("\n".join(blocks).strip() + "\n", encoding="utf-8")
    return out_path
