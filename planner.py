from __future__ import annotations

import json
from groq import Groq
from omnimedia import config
from omnimedia.schema import SceneGraph

SYSTEM_PROMPT = """You are a video scene planner. Convert the user's input text into a strict JSON object matching this schema:
{
  "title": "Short title",
  "scenes": [
    {
      "narration": "Concise spoken narration (1-2 sentences)",
      "search_query": "2-4 word concrete visual stock video query",
      "max_duration": 6.0
    }
  ]
}
Return ONLY valid JSON with no markdown fences or extra commentary."""


def _extract_json(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "
".join(lines).strip()
    return text


def plan_scenes(source_text: str, max_retries: int = 2) -> SceneGraph:
    if not config.GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file.")

    client = Groq(api_key=config.GROQ_API_KEY)
    last_error: Exception | None = None
    prompt = f"Create a scene graph for:\n\n{source_text.strip()}"

    for attempt in range(max_retries + 1):
        correction_note = ""
        if attempt > 0 and last_error is not None:
            correction_note = f"\n\nPrevious output failed validation: {last_error}. Fix the JSON strictly."

        response = client.chat.completions.create(
            model=config.GROQ_MODEL,
            temperature=0.2,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt + correction_note},
            ],
        )
        content = response.choices[0].message.content or ""
        try:
            parsed = json.loads(_extract_json(content))
            return SceneGraph.model_validate(parsed)
        except Exception as exc:
            last_error = exc

    raise ValueError(f"Failed to generate a valid SceneGraph after {max_retries + 1} attempts: {last_error}")
