from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class FolderCreate(BaseModel):
    name: str


class FolderUpdate(BaseModel):
    name: str | None = None


class FolderResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FolderListResponse(BaseModel):
    items: list[FolderResponse]
    total: int
    page: int
    page_size: int


class FolderCreateResponse(BaseModel):
    data: FolderResponse
    message: str