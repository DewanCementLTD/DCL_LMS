from fastapi import APIRouter, UploadFile, File, Form, Request, HTTPException
from typing import Optional

from services.upload_service import save_image_file
from repositories.upload_repository import (
    insert_upload_record,
    get_uploads_by_empcode,
    get_all_uploads,
)

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/")
async def upload_image(
    request: Request,
    file: UploadFile = File(...),
    empcode: str = Form(...),
    mobile_no: str = Form(""),
    attendance_type: Optional[str] = Form(None),
    latitude: Optional[str] = Form(None),
    longitude: Optional[str] = Form(None),
    accuracy: Optional[str] = Form(None),
    location_name: Optional[str] = Form(None),
    address: Optional[str] = Form(None),
    formatted_address: Optional[str] = Form(None),
    device_type: Optional[str] = Form(None),
    device_info: Optional[str] = Form(None),
    device_model: Optional[str] = Form(None),
    device_id: Optional[str] = Form(None),
    app_version: Optional[str] = Form(None),
    timestamp_str: Optional[str] = Form(None),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")

    # Derive client IP
    client_ip = request.headers.get("X-Forwarded-For", "")
    if not client_ip:
        client_ip = request.client.host if request.client else ""

    # Save file to disk
    try:
        filename = save_image_file(file, empcode)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File save failed: {e}")

    # Insert DB record
    try:
        tid = insert_upload_record(
            empcode=empcode,
            mobile_no=mobile_no,
            screenshot_filename=filename,
            latitude=latitude,
            longitude=longitude,
            location_name=location_name,
            attendance_type=attendance_type,
            accuracy=accuracy,
            address=address,
            formatted_address=formatted_address,
            device_type=device_type,
            client_ip=client_ip,
            device_info=device_info,
            timestamp_str=timestamp_str,
            device_id=device_id,
            device_model=device_model,
            app_version=app_version,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database insert failed: {e}")

    return {
        "status": "SUCCESS",
        "tid": tid,
        "filename": filename,
        "message": "Upload recorded successfully",
    }


@router.get("/history/{empcode}")
def upload_history(empcode: str, limit: int = 50):
    rows = get_uploads_by_empcode(empcode, limit=limit)
    return {"items": rows, "total": len(rows)}


@router.get("/all")
def all_uploads(limit: int = 100):
    rows = get_all_uploads(limit=limit)
    return {"items": rows, "total": len(rows)}
