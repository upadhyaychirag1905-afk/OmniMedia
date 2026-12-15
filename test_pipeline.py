from pathlib import Path
from omnimedia.schema import SceneGraph
from omnimedia.subtitles import SubtitleEntry, build_srt, format_srt_timestamp


def test_scene_graph_validation():
    graph = SceneGraph.model_validate(
        {
            "title": "TCP Handshake",
            "scenes": [
                {
                    "narration": "Client sends SYN to initiate connection.",
                    "search_query": "network server room",
                    "max_duration": 5.0,
                }
            ],
        }
    )
    assert graph.title == "TCP Handshake"
    assert len(graph.scenes) == 1


def test_srt_formatting_and_generation(tmp_path: Path):
    assert format_srt_timestamp(0.0) == "00:00:00,000"
    assert format_srt_timestamp(65.5) == "00:01:05,500"

    srt_file = build_srt(
        [SubtitleEntry(index=1, start_sec=0.0, end_sec=3.2, text="Hello world")],
        tmp_path / "test.srt",
    )
    content = srt_file.read_text(encoding="utf-8")
    assert "1\n00:00:00,000 --> 00:00:03,200\nHello world" in content
