from pydantic import BaseModel, Field


class ProductionInput(BaseModel):
    theme: str = Field(min_length=3, max_length=500)
    duration_seconds: int = Field(default=60, ge=15, le=180)


class ProductionState(BaseModel):
    stage: str = "initialisation"
    status: str = "running"
    script: str = ""
    options: str = ""
    selected_style: str = ""
    provider: str = ""
    video_result: str = ""
    video_url: str = ""
    analysis: str = ""
    error: str = ""
