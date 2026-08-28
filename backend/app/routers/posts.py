from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from bson import ObjectId
from datetime import datetime, timezone
from app.db.mongo import get_posts_col
from app.core.deps import get_current_user, serialize_doc
from app.schemas.post import CreatePostRequest, PostResponse
from app.services import cloudinary_service

router = APIRouter()

@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    contents = await file.read()
    filename = file.filename or "upload"
    result = await cloudinary_service.upload_image(contents, filename)
    return {"image_url": result["secure_url"], "public_id": result["public_id"]}

@router.post("", response_model=PostResponse)
async def create_post(request: CreatePostRequest, current_user: dict = Depends(get_current_user)):
    posts = get_posts_col()
    
    if request.type not in ["text", "image"]:
        raise HTTPException(status_code=400, detail="Type must be text or image")
        
    if request.type == "text" and not request.text:
        raise HTTPException(status_code=400, detail="Text is required for text post")
        
    if request.type == "image" and not request.image_url:
        raise HTTPException(status_code=400, detail="Image URL is required for image post")
        
    post_doc = {
        "author_id": ObjectId(current_user["id"]),
        "type": request.type,
        "text": request.text,
        "caption": request.caption,
        "image_url": request.image_url,
        "cloudinary_public_id": request.cloudinary_public_id,
        "created_at": datetime.now(timezone.utc)
    }
    
    result = await posts.insert_one(post_doc)
    post_id = str(result.inserted_id)
    
    return PostResponse(
        id=post_id,
        author_id=current_user["id"],
        author_username=current_user["username"],
        author_display_name=current_user["display_name"],
        author_avatar_url=current_user.get("avatar_url"),
        type=request.type,
        text=request.text,
        caption=request.caption,
        image_url=request.image_url,
        created_at=post_doc["created_at"]
    )

@router.delete("/{post_id}")
async def delete_post(post_id: str, current_user: dict = Depends(get_current_user)):
    posts = get_posts_col()
    
    post = await posts.find_one({"_id": ObjectId(post_id)})
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
        
    if str(post["author_id"]) != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to delete this post")
        
    if post.get("type") == "image" and post.get("cloudinary_public_id"):
        await cloudinary_service.delete_image(post["cloudinary_public_id"])
        
    await posts.delete_one({"_id": ObjectId(post_id)})
    
    return {"message": "Post deleted"}
