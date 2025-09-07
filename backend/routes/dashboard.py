from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from datetime import datetime, timedelta
import random
from models import User, DashboardStats, Content, AnalyticsData, PlatformType, ContentStatus
from database import content_crud, analytics_crud
from ai_service import AIContentService
from routes.auth import get_current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_user: User = Depends(get_current_user)):
    """Get comprehensive dashboard statistics"""
    
    # Get user's content
    user_content = await content_crud.get_many(
        {"user_id": current_user.id},
        sort=[("created_at", -1)]
    )
    
    # Calculate basic stats
    total_content = len(user_content)
    published_content = len([c for c in user_content if c.get("status") == ContentStatus.PUBLISHED])
    scheduled_content = len([c for c in user_content if c.get("status") == ContentStatus.SCHEDULED])
    
    # Mock analytics data (in real app, this would come from actual platform APIs)
    total_views = sum(random.randint(100, 10000) for _ in range(published_content)) if published_content > 0 else 0
    total_likes = sum(random.randint(10, 500) for _ in range(published_content)) if published_content > 0 else 0
    total_subscribers = random.randint(1000, 100000)
    
    # Calculate growth rate (mock)
    growth_rate = round(random.uniform(-5.0, 25.0), 1)
    engagement_rate = round((total_likes / max(total_views, 1)) * 100, 2) if total_views > 0 else 0
    
    # Get top performing content
    content_with_performance = []
    for content_dict in user_content[:5]:  # Top 5
        content_obj = Content(**content_dict)
        # Mock performance data
        content_obj.analytics = {
            "views": random.randint(500, 50000),
            "likes": random.randint(50, 2000),
            "comments": random.randint(10, 200),
            "shares": random.randint(5, 100)
        }
        content_with_performance.append(content_obj)
    
    # Sort by views
    top_performing = sorted(
        content_with_performance, 
        key=lambda x: x.analytics.get("views", 0), 
        reverse=True
    )[:3]
    
    # Get recent analytics
    recent_analytics = []
    for i in range(7):  # Last 7 days
        date = datetime.utcnow() - timedelta(days=i)
        analytics = AnalyticsData(
            user_id=current_user.id,
            platform=random.choice(list(PlatformType)),
            date=date,
            metrics={
                "views": random.randint(100, 2000),
                "likes": random.randint(10, 200),
                "comments": random.randint(2, 50),
                "subscribers_gained": random.randint(0, 50)
            }
        )
        recent_analytics.append(analytics)
    
    return DashboardStats(
        total_content=total_content,
        published_content=published_content,
        scheduled_content=scheduled_content,
        total_views=total_views,
        total_likes=total_likes,
        total_subscribers=total_subscribers,
        growth_rate=growth_rate,
        engagement_rate=engagement_rate,
        top_performing_content=top_performing,
        recent_analytics=recent_analytics
    )

@router.get("/analytics/chart")
async def get_analytics_chart_data(
    days: int = 30,
    current_user: User = Depends(get_current_user)
):
    """Get analytics data for charts"""
    
    chart_data = []
    for i in range(days):
        date = datetime.utcnow() - timedelta(days=days-i-1)
        
        # Generate realistic-looking mock data with trends
        base_views = 1000 + (i * 50)  # Growing trend
        daily_variation = random.randint(-200, 400)
        views = max(0, base_views + daily_variation)
        
        likes = max(0, int(views * random.uniform(0.02, 0.08)))
        comments = max(0, int(views * random.uniform(0.005, 0.02)))
        subscribers_gained = random.randint(0, 20)
        
        chart_data.append({
            "date": date.strftime("%Y-%m-%d"),
            "views": views,
            "likes": likes,
            "comments": comments,
            "subscribers_gained": subscribers_gained,
            "engagement_rate": round((likes + comments) / max(views, 1) * 100, 2)
        })
    
    return {
        "chart_data": chart_data,
        "summary": {
            "total_views": sum(d["views"] for d in chart_data),
            "total_likes": sum(d["likes"] for d in chart_data),
            "total_comments": sum(d["comments"] for d in chart_data),
            "avg_engagement_rate": round(sum(d["engagement_rate"] for d in chart_data) / len(chart_data), 2)
        }
    }

@router.get("/ai-insights")
async def get_ai_insights(current_user: User = Depends(get_current_user)):
    """Get AI-powered insights and suggestions"""
    
    # Get user's content for context
    user_content = await content_crud.get_many(
        {"user_id": current_user.id},
        limit=20,
        sort=[("created_at", -1)]
    )
    
    content_objects = [Content(**c) for c in user_content]
    
    # Generate AI suggestions
    content_suggestions = AIContentService.generate_content_suggestions(
        current_user.id, 
        content_objects
    )
    
    # Get trending insights
    trending_insights = AIContentService.get_trending_insights(current_user.id)
    
    # Get schedule optimization
    schedule_optimization = AIContentService.optimize_content_schedule(content_objects)
    
    return {
        "content_suggestions": content_suggestions,
        "trending_insights": trending_insights,
        "schedule_optimization": schedule_optimization,
        "generated_at": datetime.utcnow()
    }

@router.get("/quick-stats")
async def get_quick_stats(current_user: User = Depends(get_current_user)):
    """Get quick stats for dashboard widgets"""
    
    # Get content counts by status
    user_content = await content_crud.get_many({"user_id": current_user.id})
    
    status_counts = {}
    for status in ContentStatus:
        status_counts[status.value] = len([c for c in user_content if c.get("status") == status.value])
    
    # Get platform distribution
    platform_counts = {}
    for platform in PlatformType:
        platform_counts[platform.value] = len([c for c in user_content if c.get("platform") == platform.value])
    
    # Get recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_content = [
        c for c in user_content 
        if datetime.fromisoformat(c.get("created_at", "").replace("Z", "+00:00")) > week_ago
    ]
    
    return {
        "status_distribution": status_counts,
        "platform_distribution": platform_counts,
        "recent_activity": {
            "content_created_this_week": len(recent_content),
            "content_published_this_week": len([c for c in recent_content if c.get("status") == ContentStatus.PUBLISHED]),
            "productivity_score": min(100, len(recent_content) * 10)
        },
        "performance_summary": {
            "best_performing_platform": max(platform_counts.items(), key=lambda x: x[1])[0] if platform_counts else "youtube",
            "most_used_status": max(status_counts.items(), key=lambda x: x[1])[0] if status_counts else "idea",
            "content_velocity": round(len(user_content) / max(1, (datetime.utcnow() - datetime.fromisoformat(user_content[-1].get("created_at", datetime.utcnow().isoformat()).replace("Z", "+00:00"))).days) if user_content else 0, 1)
        }
    }