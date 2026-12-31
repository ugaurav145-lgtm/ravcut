import json

from pydantic import BaseModel, Field


class Segment(BaseModel):
    speaker: str | None = None
    text: str = Field(min_length=1, max_length=1500)


class StoryReply(BaseModel):
    segments: list[Segment] = Field(min_length=1, max_length=12)


def parse(raw: str, allowed: set[str]) -> list[Segment]:
    starts = [i for i in (raw.find("{"), raw.find("[")) if i >= 0]
    if not starts:
        raise ValueError("No JSON")
    data, _ = json.JSONDecoder().raw_decode(raw[min(starts):])
    if isinstance(data, list):
        data = {"segments": data}
    reply = StoryReply.model_validate(data)
    for segment in reply.segments:
        if segment.speaker is not None and segment.speaker not in allowed:
            raise ValueError(f"Unknown speaker: {segment.speaker}")
    return reply.segments
