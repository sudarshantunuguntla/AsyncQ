from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class JobCreate(BaseModel):
    type: str
    input_data: str


class JobResponse(BaseModel):
    id: int
    type: str
    input_data: str
    status: str
    result: Optional[str]
    retry_count: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
