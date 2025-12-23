"""Post management endpoints."""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.db.base import get_db
from app.models.post import Post, PostStatus
from app.models.user import User, UserRole
from app.schemas.post import PostCreate, PostUpdate, PostResponse, PostWithComments, PostList
from app.schemas.comment import CommentCreate, CommentResponse
from app.api.dependencies import get_current_active_user, get_current_author, get_optional_user
from app.models.comment import Comment

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("/", response_model=List[PostList])
def get_posts(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[PostStatus] = Query(None, alias="status"),
    search: Optional[str] = Query(None, description="Full-text search in title and content"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user)
):
    """Get list of posts.
    
    - Readers can only see published posts
    - Authors can see all posts (including drafts)
    - Supports full-text search
    """
    query = db.query(Post)
    
    # Filter by status
    if status_filter:
        query = query.filter(Post.status == status_filter)
    elif current_user is None or current_user.role == UserRole.READER:
        # Readers can only see published posts
        query = query.filter(Post.status == PostStatus.PUBLISHED)
    
    # Full-text search
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Post.title.ilike(search_term),
                Post.content.ilike(search_term),
                Post.summary.ilike(search_term)
            )
        )
    
    # Order by published_at or created_at
    query = query.order_by(Post.published_at.desc().nulls_last(), Post.created_at.desc())
    
    posts = query.offset(skip).limit(limit).all()
    return posts


@router.get("/{post_id}", response_model=PostWithComments)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user)
):
    """Get a specific post by ID with comments."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Readers can only see published posts
    if (current_user is None or current_user.role == UserRole.READER) and post.status != PostStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    return post


@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    """Create a new post (authors only)."""
    db_post = Post(
        title=post_data.title,
        content=post_data.content,
        summary=post_data.summary,
        status=post_data.status,
        author_id=current_user.id,
    )
    
    # Set published_at if status is published
    if post_data.status == PostStatus.PUBLISHED:
        db_post.published_at = datetime.utcnow()
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


@router.put("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post_update: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    """Update a post (authors can only update their own posts)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Authors can only update their own posts
    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. You can only update your own posts."
        )
    
    update_data = post_update.model_dump(exclude_unset=True)
    
    # Handle status change to published
    if "status" in update_data:
        if update_data["status"] == PostStatus.PUBLISHED and post.status == PostStatus.DRAFT:
            update_data["published_at"] = datetime.utcnow()
        elif update_data["status"] == PostStatus.DRAFT:
            update_data["published_at"] = None
    
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.commit()
    db.refresh(post)
    return post


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    """Delete a post (authors can only delete their own posts)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    # Authors can only delete their own posts
    if post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. You can only delete your own posts."
        )
    
    db.delete(post)
    db.commit()
    return None


@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment_on_post(
    post_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new comment on a post."""
    # Verify post exists and is published
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    if post.status != PostStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot comment on unpublished posts"
        )
    
    db_comment = Comment(
        content=comment_data.content,
        author_id=current_user.id,
        post_id=post_id,
    )
    
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

