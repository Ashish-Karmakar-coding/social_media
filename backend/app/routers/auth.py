from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.auth import SignupRequest, LoginRequest, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.db.mongo import get_users_col
from app.core.deps import get_current_user, serialize_doc
from datetime import datetime, timezone

router = APIRouter()

@router.post("/signup", response_model=TokenResponse)
async def signup(request: SignupRequest):
    users = get_users_col()
    
    # Check email uniqueness
    if await users.find_one({"email": request.email}):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        
    # Check username uniqueness
    if await users.find_one({"username": request.username}):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
        
    hashed_pwd = hash_password(request.password)
    user_doc = {
        "email": request.email,
        "username": request.username,
        "password_hash": hashed_pwd,
        "display_name": request.display_name,
        "avatar_url": None,
        "bio": None,
        "created_at": datetime.now(timezone.utc)
    }
    
    result = await users.insert_one(user_doc)
    inserted_id = str(result.inserted_id)
    user_doc["id"] = inserted_id
    
    access_token = create_access_token(data={"sub": inserted_id})
    return TokenResponse(
        access_token=access_token,
        user={
            "id": inserted_id,
            "username": request.username,
            "display_name": request.display_name,
            "email": request.email
        }
    )

@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    users = get_users_col()
    
    identifier = request.email_or_username.lower()
    user = await users.find_one({"$or": [{"email": identifier}, {"username": identifier}]})
    
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        
    if not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        
    user = serialize_doc(user)
    access_token = create_access_token(data={"sub": user["id"]})
    return TokenResponse(
        access_token=access_token,
        user={
            "id": user["id"],
            "username": user["username"],
            "display_name": user["display_name"],
            "email": user["email"]
        }
    )

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "display_name": current_user["display_name"],
        "avatar_url": current_user.get("avatar_url"),
        "bio": current_user.get("bio"),
        "email": current_user["email"]
    }
