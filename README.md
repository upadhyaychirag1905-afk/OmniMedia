# OmniMedia
Deterministic Text-to-Scene-Graph Compilation, Neural TTS Alignment &amp; CPU-Optimized 1080p Video Synthesis Engine
# OmniMedia AI

**OmniMedia AI** is a deterministic text-to-video generation engine that turns raw topics, notes, or technical explanations into narrated, captioned MP4 videos on CPU—without requiring a local GPU.

It combines structured LLM planning (**Groq**), neural text-to-speech (**`edge-tts`**), stock video retrieval (**Pixabay API**), deterministic subtitle timing (`.srt`), and multi-stage media composition (**FFmpeg**) inside an interactive **Streamlit** studio interface.

---

## Key Features

- **Strict Scene-Graph Planning:** Converts unstructured input text into validated JSON scene graphs (`title` and `scenes` with `narration`, `search_query`, and `max_duration`) using Pydantic schemas and automatic retry/correction loops.
- **Neural Narration & Duration Alignment:** Synthesizes voiceover audio via `edge-tts` and measures exact audio duration using `ffprobe` so visual clips match narration pacing deterministically.
- **Automated Stock Footage Retrieval:** Queries the Pixabay Video API per scene (with keyword fallback and resolution selection) and downloads matching clips locally.
- **Deterministic Subtitle Generation:** Builds `.srt` subtitle files with exact millisecond timestamps aligned to scene start and end times.
- **CPU-Friendly FFmpeg Pipeline:** Scales, crops, loops, muxes audio/video per scene, concatenates clips, and burns subtitles into the final MP4 output.
- **Interactive Streamlit Studio:** Includes preset topic templates, live pipeline logs, a scene-by-scene breakdown inspector, scene graph JSON viewer/download, and MP4 download.

---

## Project Structure

```text
OmniMedia/
├── app.py                     # Streamlit UI, preset topics, pipeline runner, inspector, logs & exports
├── list_models.py             # Utility script to print Groq model IDs accessible by your API key
├── pytest.ini                 # Pytest configuration (sets pythonpath = .)
├── requirements.txt           # Python dependencies
├── .env.example               # Template for required environment variables (no real secrets)
├── .gitignore                 # Ignores secrets, caches, virtual envs, and rendered media outputs
├── SECURITY.md                # Security policy and secret-handling guidance
├── README.md                  # Project documentation
├── omnimedia/
│   ├── __init__.py            # Package exports
│   ├── config.py              # Loads .env settings and initializes working output directory
│   ├── schema.py              # Pydantic models (Scene, SceneGraph) and text normalization validators
│   ├── planner.py             # Groq JSON scene-graph generator with validation & retry handling
│   ├── tts.py                 # edge-tts speech synthesis + ffprobe duration measurement
│   ├── assets.py              # Pixabay video search, fallback query logic, and clip downloader
│   ├── subtitles.py           # SRT timestamp formatter and subtitle file builder
│   ├── renderer.py            # FFmpeg clip scaling/cropping/muxing, concatenation & subtitle burn-in
│   └── pipeline.py            # End-to-end orchestrator with progress callbacks and job folders
└── tests/
    └── test_pipeline.py       # Unit tests for SceneGraph validation and SRT formatting/generation
```

---

## How the Pipeline Works

1. **Input & Job Isolation (`omnimedia/pipeline.py`, `omnimedia/config.py`)**
   - Creates an isolated run folder under `outputs/job_<id>/` for intermediate audio, raw footage, rendered clips, subtitles, and final video output.
2. **Scene Graph Generation (`omnimedia/planner.py`, `omnimedia/schema.py`)**
   - Sends the user's text to Groq (`llama-3.3-70b-versatile` by default) requesting a structured JSON scene graph.
   - Validates output against `SceneGraph` and `Scene` constraints (`narration`, `search_query`, and `max_duration` between `2.0s` and `15.0s`), retrying with error feedback if validation fails.
3. **Narration Synthesis (`omnimedia/tts.py`)**
   - Generates speech audio for each scene via `edge-tts` using `TTS_VOICE` (default: `en-IN-NeerjaNeural`) and reads exact duration with `ffprobe`.
   - Clamps target scene duration to `min(narration.duration_sec, scene.max_duration)`.
4. **Stock Video Retrieval (`omnimedia/assets.py`)**
   - Searches Pixabay videos using each scene's `search_query` (falling back to the first word if multi-word search yields no hits) and downloads a suitable video variant.
5. **Scene Rendering, Concatenation & Subtitles (`omnimedia/subtitles.py`, `omnimedia/renderer.py`)**
   - Loops/trims footage to `target_duration`, scales and crops to target dimensions (`1920x1080` at `30 fps`, `yuv420p`, `libx264`, `aac`), and muxes narration.
   - Builds `captions.srt` across accumulated scene timestamps, concatenates clips, and burns subtitles into the final MP4.

---

## Prerequisites

- **Python 3.10+**
- **FFmpeg & FFprobe** installed on your system and available in `PATH`:
  ```bash
  ffmpeg -version
  ffprobe -version
  ```
- **API Keys:**
  - Free Groq API key from [console.groq.com](https://console.groq.com/)
  - Free Pixabay API key from [pixabay.com/api/docs](https://pixabay.com/api/docs/)

---

## Installation & Setup

1. **Clone or download the repository:**
   ```bash
   git clone [https://github.com/upadhyaychirag1905-afk/OmniMedia.git](https://github.com/upadhyaychirag1905-afk/OmniMedia.git)
   cd OmniMedia
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   Copy `.env.example` to `.env` and populate your keys:
   ```bash
   # macOS / Linux:
   cp .env.example .env
   # Windows (PowerShell):
   Copy-Item .env.example .env
   ```
   Edit `.env`:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   PIXABAY_API_KEY=your_pixabay_api_key_here
   GROQ_MODEL=llama-3.3-70b-versatile
   TTS_VOICE=en-IN-NeerjaNeural
   ```

5. **(Optional) Verify available Groq models:**
   ```bash
   python list_models.py
   ```

---

## Running Tests & Application

- **Run unit tests:**
  ```bash
  pytest
  ```

- **Start the Streamlit studio:**
  ```bash
  streamlit run app.py
  ```
  Open the local URL shown in the terminal, choose a preset topic or enter custom notes, click **Generate Video**, and inspect scenes, logs, JSON, or download the rendered MP4.

---

## Troubleshooting & Notes

- **`GROQ_API_KEY` or `PIXABAY_API_KEY` missing:** Ensure `.env` exists in the project root and contains valid, non-empty keys.
- **`ffmpeg` or `ffprobe` not found:** Install FFmpeg for your OS and restart your terminal/IDE so `PATH` updates take effect.
- **No Pixabay videos found for a query:** Refine the prompt so scene queries stay concrete and visual, or test broader visual keywords.
- **Subtitle burn-in path escaping on Windows:** `renderer.py` escapes drive colons/quotes for FFmpeg's `subtitles` filter; if a path contains unusual special characters, running from a simple folder path without spaces/symbols avoids filter parsing quirks.

---

## Security & Privacy

- **Never commit `.env` or real API keys** to Git or public repositories.
- If a key is ever exposed, revoke and regenerate it immediately in the respective provider dashboard.
- See `SECURITY.md` for security reporting guidelines.
