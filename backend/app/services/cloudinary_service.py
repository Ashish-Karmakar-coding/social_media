import cloudinary
import cloudinary.uploader
from fastapi import HTTPException
from app.core.config import settings

# Only configure Cloudinary if credentials are provided
if settings.CLOUDINARY_CLOUD_NAME:
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True
    )

async def upload_image(file_bytes: bytes, filename: str) -> dict:
    if not settings.CLOUDINARY_CLOUD_NAME:
        raise HTTPException(
            status_code=503,
            detail="Image uploads are not configured yet. Please add Cloudinary credentials."
        )
    try:
        result = cloudinary.uploader.upload(
            file_bytes,
            folder="socialmedia",
            overwrite=True,
            resource_type="image"
        )
        return {"secure_url": result["secure_url"], "public_id": result["public_id"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image upload failed: {str(e)}")

async def delete_image(public_id: str) -> None:
    if not settings.CLOUDINARY_CLOUD_NAME:
        return  # no-op if not configured
    try:
        cloudinary.uploader.destroy(public_id)
    except Exception:
        pass  # best-effort deletion
