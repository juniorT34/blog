"""Post schemas for request/response models."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.post import PostStatus
from app.schemas.user import UserPublic
from app.schemas.comment import CommentResponse


# Base schemas
class PostBase(BaseModel):
    """Base post schema."""
    title: str
    content: str
    summary: Optional[str] = None


# Request schemas
class PostCreate(PostBase):
    """Schema for creating a post."""
    status: PostStatus = PostStatus.DRAFT


class PostUpdate(BaseModel):
    """Schema for updating a post."""
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    status: Optional[PostStatus] = None


# Response schemas
class PostResponse(PostBase):
    """Schema for post response."""
    id: int
    status: PostStatus
    author_id: int
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
    author: Optional[UserPublic] = None
    
    model_config = ConfigDict(from_attributes=True)


class PostWithComments(PostResponse):
    """Post response with comments."""
    comments: list[CommentResponse] = []
    
    model_config = ConfigDict(from_attributes=True)


class PostList(BaseModel):
    """Schema for post list response."""
    id: int
    title: str
    summary: Optional[str] = None
    status: PostStatus
    author_id: int
    created_at: datetime
    published_at: Optional[datetime] = None
    author: Optional[UserPublic] = None
    
    model_config = ConfigDict(from_attributes=True)

