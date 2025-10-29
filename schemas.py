# schemas.py
from dataclasses import dataclass
from pydantic import BaseModel, Field
from typing import List

class FileRequest(BaseModel):
    filenames: List[str] = Field(
        ..., description="List of file names to process"
    )

@dataclass
class ShipmentItemFields:
    NET_WEIGHT: float = 0.0
    GROSS_WEIGHT: float = 0.0
    BOXES: int = 0
    VALUE: float = 0.0
