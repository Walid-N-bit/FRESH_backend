from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Base class for response models built from SQLAlchemy objects."""

    model_config = ConfigDict(from_attributes=True)
