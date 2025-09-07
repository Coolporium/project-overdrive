from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional, List, Dict, Any
from datetime import datetime
import os
from models import BaseDocument

class Database:
    client: Optional[AsyncIOMotorClient] = None
    database: Optional[AsyncIOMotorDatabase] = None

db_instance = Database()

async def connect_to_mongo():
    """Create database connection"""
    mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    db_name = os.environ.get('DB_NAME', 'project_overdrive')
    
    db_instance.client = AsyncIOMotorClient(mongo_url)
    db_instance.database = db_instance.client[db_name]
    
    # Create indexes for better performance
    await create_indexes()

async def close_mongo_connection():
    """Close database connection"""
    if db_instance.client:
        db_instance.client.close()

async def create_indexes():
    """Create database indexes"""
    db = db_instance.database
    
    # User indexes
    await db.users.create_index("email", unique=True)
    
    # Content indexes
    await db.content.create_index("user_id")
    await db.content.create_index("status")
    await db.content.create_index("platform")
    await db.content.create_index([("user_id", 1), ("created_at", -1)])
    
    # Analytics indexes
    await db.analytics.create_index("user_id")
    await db.analytics.create_index("content_id")
    await db.analytics.create_index([("user_id", 1), ("date", -1)])
    
    # Planning indexes
    await db.planning.create_index("user_id")
    await db.planning.create_index([("user_id", 1), ("due_date", 1)])
    
    # Notification indexes
    await db.notifications.create_index("user_id")
    await db.notifications.create_index([("user_id", 1), ("read", 1), ("created_at", -1)])

def get_database() -> AsyncIOMotorDatabase:
    """Get database instance"""
    return db_instance.database

# CRUD Operations Base Class
class BaseCRUD:
    def __init__(self, collection_name: str):
        self.collection_name = collection_name
    
    @property
    def collection(self):
        return get_database()[self.collection_name]
    
    async def create(self, data: dict) -> dict:
        """Create a new document"""
        if 'created_at' not in data:
            data['created_at'] = datetime.utcnow()
        if 'updated_at' not in data:
            data['updated_at'] = datetime.utcnow()
        
        # Ensure we have an id field
        if 'id' not in data:
            import uuid
            data['id'] = str(uuid.uuid4())
            
        result = await self.collection.insert_one(data)
        data['_id'] = str(result.inserted_id)
        return data
    
    async def get_by_id(self, doc_id: str) -> Optional[dict]:
        """Get document by ID"""
        doc = await self.collection.find_one({"id": doc_id})
        if doc:
            doc['_id'] = str(doc['_id'])
        return doc
    
    async def get_many(self, filters: dict = None, skip: int = 0, limit: int = 100, sort: List[tuple] = None) -> List[dict]:
        """Get multiple documents"""
        if filters is None:
            filters = {}
        
        cursor = self.collection.find(filters).skip(skip).limit(limit)
        
        if sort:
            cursor = cursor.sort(sort)
        
        docs = await cursor.to_list(length=limit)
        for doc in docs:
            doc['_id'] = str(doc['_id'])
        return docs
    
    async def update(self, doc_id: str, update_data: dict) -> Optional[dict]:
        """Update document"""
        update_data['updated_at'] = datetime.utcnow()
        result = await self.collection.find_one_and_update(
            {"id": doc_id},
            {"$set": update_data},
            return_document=True
        )
        if result:
            result['_id'] = str(result['_id'])
        return result
    
    async def delete(self, doc_id: str) -> bool:
        """Delete document"""
        result = await self.collection.delete_one({"id": doc_id})
        return result.deleted_count > 0
    
    async def count(self, filters: dict = None) -> int:
        """Count documents"""
        if filters is None:
            filters = {}
        return await self.collection.count_documents(filters)

# CRUD Instances
users_crud = BaseCRUD("users")
content_crud = BaseCRUD("content")
analytics_crud = BaseCRUD("analytics")
planning_crud = BaseCRUD("planning")
notifications_crud = BaseCRUD("notifications")
ai_insights_crud = BaseCRUD("ai_insights")