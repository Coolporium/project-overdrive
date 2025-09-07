from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from datetime import datetime, timedelta
from models import User, PlanningItem, PlanningItemCreate, MessageResponse
from database import planning_crud
from routes.auth import get_current_user

router = APIRouter(prefix="/planning", tags=["planning"])

@router.post("/", response_model=PlanningItem)
async def create_planning_item(
    item_data: PlanningItemCreate,
    current_user: User = Depends(get_current_user)
):
    """Create new planning item"""
    item_dict = item_data.dict()
    item_dict["user_id"] = current_user.id
    
    new_item = await planning_crud.create(item_dict)
    return PlanningItem(**new_item)

@router.get("/", response_model=List[PlanningItem])
async def get_planning_items(
    completed: Optional[bool] = None,
    item_type: Optional[str] = None,
    priority: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
):
    """Get user's planning items"""
    filters = {"user_id": current_user.id}
    
    if completed is not None:
        filters["completed"] = completed
    if item_type:
        filters["item_type"] = item_type
    if priority:
        filters["priority"] = priority
    
    items = await planning_crud.get_many(
        filters,
        skip=skip,
        limit=limit,
        sort=[("due_date", 1), ("priority", 1)]
    )
    
    return [PlanningItem(**item) for item in items]

@router.get("/calendar")
async def get_calendar_data(
    start_date: str,  # YYYY-MM-DD format
    end_date: str,    # YYYY-MM-DD format
    current_user: User = Depends(get_current_user)
):
    """Get planning items for calendar view"""
    try:
        start_dt = datetime.fromisoformat(start_date)
        end_dt = datetime.fromisoformat(end_date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Get items within date range
    items = await planning_crud.get_many({
        "user_id": current_user.id,
        "due_date": {
            "$gte": start_dt,
            "$lte": end_dt
        }
    })
    
    # Group items by date
    calendar_data = {}
    for item in items:
        if item.get("due_date"):
            date_key = item["due_date"].strftime("%Y-%m-%d")
            if date_key not in calendar_data:
                calendar_data[date_key] = []
            calendar_data[date_key].append(PlanningItem(**item))
    
    return calendar_data

@router.get("/upcoming")
async def get_upcoming_items(
    days: int = 7,
    current_user: User = Depends(get_current_user)
):
    """Get upcoming planning items"""
    end_date = datetime.utcnow() + timedelta(days=days)
    
    items = await planning_crud.get_many({
        "user_id": current_user.id,
        "completed": False,
        "due_date": {
            "$gte": datetime.utcnow(),
            "$lte": end_date
        }
    }, sort=[("due_date", 1)])
    
    return [PlanningItem(**item) for item in items]

@router.put("/{item_id}", response_model=PlanningItem)
async def update_planning_item(
    item_id: str,
    item_data: PlanningItemCreate,
    current_user: User = Depends(get_current_user)
):
    """Update planning item"""
    # Check if item exists and belongs to user
    existing_item = await planning_crud.get_by_id(item_id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Planning item not found")
    
    if existing_item["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this item")
    
    # Update item
    update_data = item_data.dict()
    updated_item = await planning_crud.update(item_id, update_data)
    
    return PlanningItem(**updated_item)

@router.patch("/{item_id}/complete", response_model=PlanningItem)
async def toggle_item_completion(
    item_id: str,
    current_user: User = Depends(get_current_user)
):
    """Toggle planning item completion status"""
    # Check if item exists and belongs to user
    existing_item = await planning_crud.get_by_id(item_id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Planning item not found")
    
    if existing_item["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this item")
    
    # Toggle completion
    new_status = not existing_item.get("completed", False)
    updated_item = await planning_crud.update(item_id, {"completed": new_status})
    
    return PlanningItem(**updated_item)

@router.delete("/{item_id}", response_model=MessageResponse)
async def delete_planning_item(
    item_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete planning item"""
    # Check if item exists and belongs to user
    existing_item = await planning_crud.get_by_id(item_id)
    if not existing_item:
        raise HTTPException(status_code=404, detail="Planning item not found")
    
    if existing_item["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this item")
    
    # Delete item
    success = await planning_crud.delete(item_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete planning item")
    
    return MessageResponse(message="Planning item deleted successfully")