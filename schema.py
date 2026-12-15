from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class Scene(BaseModel):
    narration: str = Field(..., min_length=1, description="Spoken narration text for this scene.")
    search_query: str = Field(..., min_length=1, description="Stock footage search query for Pixabay.")
    max_duration: float = Field(default=6.0, ge=2.0, le=15.0, description="Max clip duration in seconds.")

    @field_validator("narration", "search_query")
    @classmethod
    def strip_non_empty(cls, v: str) -> str:
        cleaned = " ".join(v.split()).strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned


class SceneGraph(BaseModel):
    title: str = Field(..., min_length=1)
    scenes: list[Scene] = Field(..., min_length=1, max_length=20)
