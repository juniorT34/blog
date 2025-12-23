"""Comment schemas for request/response models."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.schemas.user import UserPublic


# Base schemas
class CommentBase(BaseModel):
    """Base comment schema."""
    content: str


# Request schemas
class CommentCreate(CommentBase):
    """Schema for creating a comment."""
    pass


class CommentUpdate(BaseModel):
    """Schema for updating a comment."""
    content: Optional[str] = None


# Response schemas
class CommentResponse(CommentBase):
    """Schema for comment response."""
    id: int
    author_id: int
    post_id: int
    created_at: datetime
    updated_at: datetime
    author: Optional[UserPublic] = None
    
    model_config = ConfigDict(from_attributes=True)

