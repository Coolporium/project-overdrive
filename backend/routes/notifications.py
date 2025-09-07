from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Dict, Optional
from pydantic import BaseModel
import json
from datetime import datetime
from models import User, Notification, MessageResponse
from database import notifications_crud
from routes.auth import get_current_user

router = APIRouter(prefix="/notifications", tags=["notifications"])

class NotificationCreate(BaseModel):
    title: str
    message: str
    notification_type: str = "info"
    action_url: Optional[str] = None

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_personal_message(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            try:
                await self.active_connections[user_id].send_text(json.dumps(message))
            except:
                # Connection might be closed, remove it
                self.disconnect(user_id)

    async def broadcast_to_user(self, message: dict, user_id: str):
        await self.send_personal_message(message, user_id)

manager = ConnectionManager()

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive and listen for client messages
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_text(f"Received: {data}")
    except WebSocketDisconnect:
        manager.disconnect(user_id)

@router.get("/", response_model=List[Notification])
async def get_notifications(
    read: bool = None,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user)
):
    """Get user notifications"""
    filters = {"user_id": current_user.id}
    
    if read is not None:
        filters["read"] = read
    
    notifications = await notifications_crud.get_many(
        filters,
        skip=skip,
        limit=limit,
        sort=[("created_at", -1)]
    )
    
    return [Notification(**notif) for notif in notifications]

@router.post("/", response_model=Notification)
async def create_notification(
    notification_data: NotificationCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new notification"""
    notification_dict = {
        "user_id": current_user.id,
        "title": notification_data.title,
        "message": notification_data.message,
        "type": notification_data.notification_type,
        "action_url": notification_data.action_url,
        "read": False
    }
    
    notification = await notifications_crud.create(notification_dict)
    notification_obj = Notification(**notification)
    
    # Send real-time notification via WebSocket
    await manager.send_personal_message({
        "type": "new_notification",
        "data": notification_obj.dict()
    }, current_user.id)
    
    return notification_obj

@router.patch("/{notification_id}/read", response_model=Notification)
async def mark_as_read(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Mark notification as read"""
    # Check if notification exists and belongs to user
    existing_notification = await notifications_crud.get_by_id(notification_id)
    if not existing_notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    if existing_notification["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Mark as read
    updated_notification = await notifications_crud.update(notification_id, {"read": True})
    return Notification(**updated_notification)

@router.patch("/mark-all-read", response_model=MessageResponse)
async def mark_all_as_read(current_user: User = Depends(get_current_user)):
    """Mark all notifications as read"""
    # Get all unread notifications
    unread_notifications = await notifications_crud.get_many({
        "user_id": current_user.id,
        "read": False
    })
    
    # Mark them all as read
    updated_count = 0
    for notification in unread_notifications:
        await notifications_crud.update(notification["id"], {"read": True})
        updated_count += 1
    
    return MessageResponse(
        message=f"Marked {updated_count} notifications as read",
        data={"updated_count": updated_count}
    )

@router.delete("/{notification_id}", response_model=MessageResponse)
async def delete_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete notification"""
    # Check if notification exists and belongs to user
    existing_notification = await notifications_crud.get_by_id(notification_id)
    if not existing_notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    if existing_notification["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Delete notification
    success = await notifications_crud.delete(notification_id)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete notification")
    
    return MessageResponse(message="Notification deleted successfully")

# Helper function to create system notifications
async def create_system_notification(user_id: str, title: str, message: str, notification_type: str = "info"):
    """Create a system notification"""
    notification_data = {
        "user_id": user_id,
        "title": title,
        "message": message,
        "type": notification_type,
        "read": False
    }
    
    notification = await notifications_crud.create(notification_data)
    notification_obj = Notification(**notification)
    
    # Send real-time notification via WebSocket
    await manager.send_personal_message({
        "type": "new_notification",
        "data": notification_obj.dict()
    }, user_id)
    
    return notification_obj