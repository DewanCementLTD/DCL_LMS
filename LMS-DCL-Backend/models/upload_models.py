from pydantic import BaseModel
from typing import Optional


class UploadRecord(BaseModel):
    tid: int
    empcode: str
    attendance_type: Optional[str] = None
    screenshot_filename: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    location_name: Optional[str] = None
    formatted_address: Optional[str] = None
    upload_date: Optional[str] = None
    upload_time: Optional[str] = None
    device_type: Optional[str] = None
    device_model: Optional[str] = None
    client_ip: Optional[str] = None
    app_version: Optional[str] = None


class UploadListResponse(BaseModel):
    items: list[UploadRecord]
    total: int
