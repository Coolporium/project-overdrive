from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid

# Enums
class ContentType(str, Enum):
    VIDEO = "video"
    STREAM = "stream"
    SHORT = "short"
    PODCAST = "podcast"

class ContentStatus(str, Enum):
    IDEA = "idea"
    PLANNED = "planned"
    RECORDING = "recording"
    EDITING = "editing"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    ARCHIVED = "archived"

class PlatformType(str, Enum):
    YOUTUBE = "youtube"
    TWITCH = "twitch"
    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    TWITTER = "twitter"

# Base Models
class BaseDocument(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# User Models
class User(BaseDocument):
    email: str
    name: str
    avatar_url: Optional[str] = None
    timezone: str = "UTC"
    preferences: Dict[str, Any] = Field(default_factory=dict)
    connected_platforms: List[str] = Field(default_factory=list)

class UserCreate(BaseModel):
    email: str
    name: str
    avatar_url: Optional[str] = None
    timezone: str = "UTC"

# Content Models
class Content(BaseDocument):
    user_id: str
    title: str
    description: Optional[str] = None
    content_type: ContentType
    status: ContentStatus = ContentStatus.IDEA
    platform: PlatformType
    tags: List[str] = Field(default_factory=list)
    thumbnail_url: Optional[str] = None
    duration_minutes: Optional[int] = None
    scheduled_date: Optional[datetime] = None
    published_date: Optional[datetime] = None
    analytics: Dict[str, Any] = Field(default_factory=dict)
    ai_suggestions: List[str] = Field(default_factory=list)

class ContentCreate(BaseModel):
    title: str
    description: Optional[str] = None
    content_type: ContentType
    platform: PlatformType
    tags: List[str] = Field(default_factory=list)
    duration_minutes: Optional[int] = None
    scheduled_date: Optional[datetime] = None

class ContentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ContentStatus] = None
    tags: Optional[List[str]] = None
    scheduled_date: Optional[datetime] = None

# Analytics Models
class AnalyticsData(BaseDocument):
    user_id: str
    content_id: Optional[str] = None
    platform: PlatformType
    date: datetime
    metrics: Dict[str, Any] = Field(default_factory=dict)
    # metrics can include: views, likes, comments, shares, watch_time, etc.

class DashboardStats(BaseModel):
    total_content: int
    published_content: int
    scheduled_content: int
    total_views: int
    total_likes: int
    total_subscribers: int
    growth_rate: float
    engagement_rate: float
    top_performing_content: List[Content]
    recent_analytics: List[AnalyticsData]

# Planning Models
class PlanningItem(BaseDocument):
    user_id: str
    title: str
    description: Optional[str] = None
    item_type: str  # "task", "event", "deadline", "reminder"
    priority: str  # "low", "medium", "high", "urgent"
    due_date: Optional[datetime] = None
    completed: bool = False
    related_content_id: Optional[str] = None
    color: str = "#3B82F6"

class PlanningItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    item_type: str = "task"
    priority: str = "medium"
    due_date: Optional[datetime] = None
    related_content_id: Optional[str] = None
    color: str = "#3B82F6"

# Notification Models
class Notification(BaseDocument):
    user_id: str
    title: str
    message: str
    type: str  # "info", "success", "warning", "error"
    read: bool = False
    action_url: Optional[str] = None

# AI Models
class AIInsight(BaseDocument):
    user_id: str
    content_id: Optional[str] = None
    insight_type: str  # "performance", "trend", "suggestion", "optimization"
    title: str
    description: str
    confidence_score: float = 0.0
    data: Dict[str, Any] = Field(default_factory=dict)

# Response Models
class MessageResponse(BaseModel):
    message: str
    success: bool = True
    data: Optional[Any] = None