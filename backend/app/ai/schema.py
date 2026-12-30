from pydantic import BaseModel, Field


class Segment(BaseModel):
    speaker: str | None = None
    text: str = Field(min_length=1, max_length=1500)


class StoryReply(BaseModel):
    segments: list[Segment] = Field(min_length=1, max_length=12)


def parse(raw: str, allowed: set[str]) -> list[Segment]:
    reply = StoryReply.model_validate_json(raw[raw.find("{"):raw.rfind("}") + 1])
    for segment in reply.segments:
        if segment.speaker is not None and segment.speaker not in allowed:
            raise ValueError(f"Unknown speaker: {segment.speaker}")
    return reply.segments
