from __future__ import annotations

import uuid
from pathlib import Path
from typing import Callable
from omnimedia import config
from omnimedia.assets import fetch_stock_video
from omnimedia.planner import plan_scenes
from omnimedia.renderer import concat_and_burn_subtitles, render_scene_clip
from omnimedia.schema import SceneGraph
from omnimedia.subtitles import SubtitleEntry, build_srt
from omnimedia.tts import synthesize_narration

ProgressCallback = Callable[[str], None] | None


def _emit(progress: ProgressCallback, message: str) -> None:
    if progress is not None:
        progress(message)


def run(text: str, progress: ProgressCallback = None) -> tuple[Path, SceneGraph]:
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    job_dir = config.WORK_DIR / f"job_{uuid.uuid4().hex[:8]}"
    job_dir.mkdir(parents=True, exist_ok=True)

    _emit(progress, "Planning scene graph with Groq...")
    graph = plan_scenes(text)

    scene_clips: list[Path] = []
    subtitles: list[SubtitleEntry] = []
    cursor_sec = 0.0

    for idx, scene in enumerate(graph.scenes, start=1):
        _emit(progress, f"[Scene {idx}/{len(graph.scenes)}] Synthesizing narration...")
        audio_path = job_dir / f"scene_{idx:02d}.mp3"
        narration = synthesize_narration(scene.narration, audio_path)

        target_duration = min(narration.duration_sec, scene.max_duration)

        _emit(progress, f"[Scene {idx}/{len(graph.scenes)}] Fetching stock footage for '{scene.search_query}'...")
        raw_clip = job_dir / f"raw_{idx:02d}.mp4"
        fetch_stock_video(scene.search_query, raw_clip)

        _emit(progress, f"[Scene {idx}/{len(graph.scenes)}] Rendering 1080p clip...")
        rendered_clip = job_dir / f"clip_{idx:02d}.mp4"
        render_scene_clip(
            video_in=raw_clip,
            audio_in=narration.audio_path,
            out_mp4=rendered_clip,
            duration_sec=target_duration,
        )
        scene_clips.append(rendered_clip)

        subtitles.append(
            SubtitleEntry(
                index=idx,
                start_sec=cursor_sec,
                end_sec=cursor_sec + target_duration,
                text=scene.narration,
            )
        )
        cursor_sec += target_duration

    _emit(progress, "Generating SRT subtitles...")
    srt_path = build_srt(subtitles, job_dir / "captions.srt")

    _emit(progress, "Concatenating scenes and burning subtitles...")
    final_mp4 = job_dir / "final_1080p.mp4"
    concat_and_burn_subtitles(scene_clips=scene_clips, srt_path=srt_path, out_mp4=final_mp4)

    _emit(progress, "Render complete.")
    return final_mp4, graph
