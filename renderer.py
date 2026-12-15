from __future__ import annotations

import subprocess
from pathlib import Path


def _run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", *args]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{proc.stderr.strip()}")


def render_scene_clip(
    video_in: Path,
    audio_in: Path,
    out_mp4: Path,
    duration_sec: float,
    width: int = 1920,
    height: int = 1080,
    fps: int = 30,
) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},"
        f"fps={fps},format=yuv420p"
    )
    _run_ffmpeg(
        [
            "-stream_loop",
            "-1",
            "-i",
            str(video_in),
            "-i",
            str(audio_in),
            "-t",
            f"{duration_sec:.3f}",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "22",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            str(out_mp4),
        ]
    )
    return out_mp4


def concat_and_burn_subtitles(
    scene_clips: list[Path],
    srt_path: Path | None,
    out_mp4: Path,
) -> Path:
    if not scene_clips:
        raise ValueError("No scene clips provided for concatenation.")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    concat_list = out_mp4.parent / "concat_list.txt"
    concat_list.write_text(
        "\n".join(f"file '{clip.resolve().as_posix()}'" for clip in scene_clips) + "\n",
        encoding="utf-8",
    )

    merged_raw = out_mp4.parent / "_merged_raw.mp4"
    _run_ffmpeg(
        [
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(merged_raw),
        ]
    )

    if srt_path and srt_path.exists():
        escaped_srt = srt_path.resolve().as_posix().replace(":", "\\:").replace("'", "\\'")
        _run_ffmpeg(
            [
                "-i",
                str(merged_raw),
                "-vf",
                f"subtitles='{escaped_srt}'",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "22",
                "-c:a",
                "copy",
                str(out_mp4),
            ]
        )
    else:
        merged_raw.replace(out_mp4)

    return out_mp4
