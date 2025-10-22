from __future__ import annotations

from sqlmodel import Field, SQLModel
from datetime import datetime
from typing import Optional


class State(SQLModel, table=True):
    id: Optional[int] = Field(default=1, primary_key=True)
    access_answer_hash: str
    status: str = Field(default="pending")  # 'pending', 'viewed', 'answered'
    response: Optional[str] = Field(default=None)  # 'yes', 'no', or None
    last_viewed_at: Optional[datetime] = Field(default=None)