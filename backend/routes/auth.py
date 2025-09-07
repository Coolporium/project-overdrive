from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Optional
import jwt
import os
from datetime import datetime, timedelta
from models import User, UserCreate, MessageResponse
from database import users_crud

router = APIRouter(prefix="/auth", tags=["authentication"])

SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "your-secret-key-change-this")
ALGORITHM = "HS256"

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(authorization: str = Header(None)) -> User:
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    try:
        # Extract token from "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header format")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_dict = await users_crud.get_by_id(user_id)
    if user_dict is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return User(**user_dict)

@router.post("/register", response_model=MessageResponse)
async def register(user_data: UserCreate):
    """Register a new user"""
    # Check if user already exists
    existing_users = await users_crud.get_many({"email": user_data.email})
    if existing_users:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Create new user
    user_dict = user_data.dict()
    new_user = await users_crud.create(user_dict)
    
    # Create access token
    access_token = create_access_token(data={"sub": new_user["id"]})
    
    return MessageResponse(
        message="User registered successfully",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "user": User(**new_user)
        }
    )

@router.post("/login", response_model=MessageResponse)
async def login(email: str, name: str = None):
    """Login or create user (simplified for demo)"""
    # Try to find existing user
    existing_users = await users_crud.get_many({"email": email})
    
    if existing_users:
        user = existing_users[0]
    else:
        # Create new user if doesn't exist
        user_data = UserCreate(email=email, name=name or email.split("@")[0])
        user = await users_crud.create(user_data.dict())
    
    # Create access token
    access_token = create_access_token(data={"sub": user["id"]})
    
    return MessageResponse(
        message="Login successful",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "user": User(**user)
        }
    )

@router.get("/me", response_model=User)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user