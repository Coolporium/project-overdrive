from typing import List, Dict, Any
import random
from datetime import datetime, timedelta
from .models import Content, ContentType, PlatformType

class AIContentService:
    """AI-powered content suggestions and insights"""
    
    # Mock data for AI suggestions
    TRENDING_TOPICS = [
        "AI and Technology", "Productivity Tips", "Creative Process", "Behind the Scenes",
        "Tutorial Content", "Industry Insights", "Personal Growth", "Collaborative Content",
        "Live Streaming", "Community Building", "Brand Storytelling", "Educational Content"
    ]
    
    TITLE_TEMPLATES = {
        ContentType.VIDEO: [
            "The Ultimate Guide to {topic}",
            "5 {topic} Mistakes Everyone Makes",
            "How I {topic} in 30 Days",
            "{topic}: What They Don't Tell You",
            "My {topic} Journey: Lessons Learned"
        ],
        ContentType.STREAM: [
            "Live {topic} Session",
            "Building {topic} Together",
            "Q&A: Everything About {topic}",
            "{topic} Deep Dive Stream",
            "Community {topic} Challenge"
        ],
        ContentType.SHORT: [
            "Quick {topic} Tip",
            "{topic} in 60 Seconds",
            "Daily {topic} Hack",
            "{topic} Before & After",
            "{topic} Mini Tutorial"
        ]
    }
    
    @staticmethod
    def generate_content_suggestions(user_id: str, content_history: List[Content] = None) -> List[Dict[str, Any]]:
        """Generate AI-powered content suggestions"""
        suggestions = []
        
        # Analyze user's content history to suggest related topics
        if content_history:
            user_topics = set()
            for content in content_history[-10:]:  # Last 10 pieces of content
                user_topics.update(content.tags)
        else:
            user_topics = set()
        
        # Generate suggestions based on trending topics and user history
        selected_topics = random.sample(AIContentService.TRENDING_TOPICS, 5)
        
        for topic in selected_topics:
            content_type = random.choice(list(ContentType))
            platform = random.choice(list(PlatformType))
            
            # Generate title based on content type
            title_template = random.choice(AIContentService.TITLE_TEMPLATES[content_type])
            title = title_template.format(topic=topic)
            
            # Generate tags
            base_tags = [topic.lower().replace(" ", "_")]
            if user_topics:
                base_tags.extend(random.sample(list(user_topics), min(2, len(user_topics))))
            base_tags.extend(random.sample(["trending", "popular", "education", "entertainment"], 2))
            
            suggestion = {
                "title": title,
                "content_type": content_type,
                "platform": platform,
                "tags": list(set(base_tags)),
                "confidence_score": round(random.uniform(0.7, 0.95), 2),
                "reasoning": f"This {content_type.value} about {topic} is trending and aligns with your content style.",
                "estimated_performance": {
                    "views": random.randint(1000, 50000),
                    "engagement_rate": round(random.uniform(3.5, 8.2), 1)
                }
            }
            suggestions.append(suggestion)
        
        return suggestions
    
    @staticmethod
    def analyze_content_performance(content: Content, analytics_data: List[Dict] = None) -> Dict[str, Any]:
        """Analyze content performance and provide insights"""
        if not analytics_data:
            # Mock analytics data
            analytics_data = [
                {"views": random.randint(500, 10000), "likes": random.randint(50, 500), 
                 "comments": random.randint(10, 100), "shares": random.randint(5, 50)}
            ]
        
        latest_analytics = analytics_data[0] if analytics_data else {}
        views = latest_analytics.get("views", 0)
        likes = latest_analytics.get("likes", 0)
        comments = latest_analytics.get("comments", 0)
        
        engagement_rate = ((likes + comments) / max(views, 1)) * 100
        
        insights = {
            "performance_score": min(100, (views / 100) + (engagement_rate * 10)),
            "engagement_rate": round(engagement_rate, 2),
            "key_insights": [],
            "recommendations": []
        }
        
        # Generate insights based on performance
        if engagement_rate > 5:
            insights["key_insights"].append("High engagement rate - audience loves this content!")
            insights["recommendations"].append("Create similar content to maintain engagement")
        elif engagement_rate < 2:
            insights["key_insights"].append("Low engagement - consider improving content quality")
            insights["recommendations"].append("Try different formats or topics")
        
        if views > 5000:
            insights["key_insights"].append("Strong view count - good topic selection")
        elif views < 1000:
            insights["recommendations"].append("Optimize title and thumbnail for better discoverability")
        
        return insights
    
    @staticmethod
    def get_trending_insights(user_id: str) -> List[Dict[str, Any]]:
        """Get trending insights and opportunities"""
        insights = []
        
        # Mock trending insights
        trending_data = [
            {
                "type": "trend",
                "title": "AI Content is Surging",
                "description": "AI-related content has seen 340% increase in engagement",
                "confidence": 0.89,
                "action": "Create AI-focused content this week"
            },
            {
                "type": "opportunity",
                "title": "Best Posting Time Identified",
                "description": "Your audience is most active Tuesday-Thursday, 7-9 PM",
                "confidence": 0.76,
                "action": "Schedule content during peak hours"
            },
            {
                "type": "performance",
                "title": "Short-form Content Performing Well",
                "description": "Your short-form content has 2.3x higher engagement",
                "confidence": 0.82,
                "action": "Increase short-form content production"
            }
        ]
        
        return trending_data
    
    @staticmethod
    def optimize_content_schedule(content_list: List[Content]) -> Dict[str, Any]:
        """Optimize content posting schedule using AI"""
        optimal_times = {
            PlatformType.YOUTUBE: {"days": ["Tuesday", "Thursday"], "hours": [14, 20]},
            PlatformType.TWITCH: {"days": ["Friday", "Saturday"], "hours": [19, 21]},
            PlatformType.TIKTOK: {"days": ["Monday", "Wednesday", "Friday"], "hours": [18, 20]},
            PlatformType.INSTAGRAM: {"days": ["Tuesday", "Thursday", "Sunday"], "hours": [11, 15, 19]}
        }
        
        suggestions = []
        for content in content_list:
            if content.status in ["planned", "scheduled"] and content.platform in optimal_times:
                optimal = optimal_times[content.platform]
                suggestions.append({
                    "content_id": content.id,
                    "content_title": content.title,
                    "current_schedule": content.scheduled_date,
                    "suggested_days": optimal["days"],
                    "suggested_hours": optimal["hours"],
                    "reason": f"Optimal posting times for {content.platform.value}"
                })
        
        return {
            "total_suggestions": len(suggestions),
            "schedule_optimizations": suggestions,
            "estimated_improvement": "23% increase in reach"
        }