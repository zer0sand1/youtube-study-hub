from pydantic import BaseModel
from typing import List


class VideoCreate(BaseModel):
    url: str
    folder_name: str
    tags: List[str] = []
