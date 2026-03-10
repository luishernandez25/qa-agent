from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid


class TestCase(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    feature: str
    type: str  # "functional", "edge_case", "negative", "performance"
    priority: str  # "high", "medium", "low"
    preconditions: str
    steps: str
    expected_result: str
    tags: str  # comma-separated
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return self.model_dump()
