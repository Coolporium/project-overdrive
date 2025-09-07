from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from ..models import User, Content, ContentCreate, ContentUpdate, ContentStatus, ContentType, PlatformType, MessageResponse
from ..database import content_crud
from ..ai_service import AIContentService
from .auth import get_current_user

router = APIRouter(prefix="/content", tags=["content"])

@router.post("/", response_model=Content)
async def create_content(
    content_data: ContentCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new content"""
    content_dict = content_data.dict()
    content_dict["user_id"] = current_user.id
    content_dict["status"] = ContentStatus.IDEA
    
    # Generate AI suggestions for new content
    content_dict["ai_suggestions"] = [
        "Consider adding trending hashtags for better discoverability",
        "Optimal posting time for this platform is Tuesday-Thursday, 7-9 PM",
        "Similar content performed well - consider creating a series"
    ]
    
    new_content = await content_crud.create(content_dict)
    return Content(**new_content)

@router.get("/", response_model=List[Content])
async def get_user_content(
    status: Optional[ContentStatus] = None,
    platform: Optional[PlatformType] = None,
    content_type: Optional[ContentType] = None,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user)
):
    """Get user's content with optional filters"""
    filters = {"user_id": current_user.id}
    
    if status:
        filters["status"] = status
    if platform:
        filters["platform"] = platform
    if content_type:
        filters["content_type"] = content_type
    
    content_list = await content_crud.get_many(
        filters,
        skip=skip,
        limit=limit,
        sort=[("created_at", -1)]
    )
    
    return [Content(**content) for content in content_list]

@router.get("/{content_id}", response_model=Content)
async def get_content(
    content_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get specific content by ID"""
    content = await content_crud.get_by_id(content_id)
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    if content["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this content")
    
    return Content(**content)

@router.put("/{content_id}", response_model=Content)
async def update_content(
    content_id: str,
    content_update: ContentUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update content"""
    # Check if content exists and belongs to user
    existing_content = await content_crud.get_by_id(content_id)
    if not existing_content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    if existing_content["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this content")
    
    # Update content
    update_data = content_update.dict(exclude_unset=True)
    updated_content = await content_crud.update(content_id, update_data)
    
    return Content(**updated_content)

@router.delete("/{content_id}", response_model=MessageResponse)
async def delete_content(
    content_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete content"""
    # Check if content exists and belongs to user
    existing_content = await content_crud.get_by_id(content_id)
    if not existing_content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    if existing_content["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this content")
    
    # Delete content
    success = await content_crud.delete(content_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete content")
    
    return MessageResponse(message="Content deleted successfully")

@router.post("/{content_id}/analyze", response_model=dict)
async def analyze_content_performance(
    content_id: str,
    current_user: User = Depends(get_current_user)
):
    """Analyze content performance using AI"""
    # Check if content exists and belongs to user
    content_dict = await content_crud.get_by_id(content_id)
    if not content_dict:
        raise HTTPException(status_code=404, detail="Content not found")
    
    if content_dict["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to access this content")
    
    content = Content(**content_dict)
    
    # Get AI analysis
    analysis = AIContentService.analyze_content_performance(content)
    
    return {
        "content_id": content_id,
        "analysis": analysis,
        "analyzed_at": datetime.utcnow()
    }

@router.get("/suggestions/ai")
async def get_content_suggestions(
    current_user: User = Depends(get_current_user)
):
    """Get AI-powered content suggestions"""
    # Get user's recent content for context
    recent_content = await content_crud.get_many(
        {"user_id": current_user.id},
        limit=10,
        sort=[("created_at", -1)]
    )
    
    content_objects = [Content(**c) for c in recent_content]
    suggestions = AIContentService.generate_content_suggestions(current_user.id, content_objects)
    
    return {
        "suggestions": suggestions,
        "generated_at": datetime.utcnow()
    }

@router.post("/bulk-update", response_model=MessageResponse)
async def bulk_update_content(
    content_ids: List[str],
    update_data: ContentUpdate,
    current_user: User = Depends(get_current_user)
):
    """Bulk update multiple content items"""
    updated_count = 0
    
    for content_id in content_ids:
        # Check if content exists and belongs to user
        existing_content = await content_crud.get_by_id(content_id)
        if existing_content and existing_content["user_id"] == current_user.id:
            await content_crud.update(content_id, update_data.dict(exclude_unset=True))
            updated_count += 1
    
    return MessageResponse(
        message=f"Successfully updated {updated_count} content items",
        data={"updated_count": updated_count}
    )