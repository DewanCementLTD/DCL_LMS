import traceback
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from routers.auth_router import router as auth_router
from routers.attendance_router import router as attendance_router
from routers.face_router import router as face_router
from routers.hr_router import router as hr_router
from routers.hrms_router import router as hrms_router
from routers.location_router import router as location_router
from routers.recruitment_router import router as recruitment_router
from routers.reference_router import router as reference_router
from routers.location_tracking_router import router as location_tracking_router
from routers.upload_router import router as upload_router

app = FastAPI(title="LMS DCL API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded images as static files
uploads_dir = Path(__file__).parent / "uploads"
uploads_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")

app.include_router(auth_router)
app.include_router(attendance_router)
app.include_router(face_router)
app.include_router(hr_router)
app.include_router(hrms_router)
app.include_router(location_router)
app.include_router(recruitment_router)
app.include_router(reference_router)
app.include_router(location_tracking_router)
app.include_router(upload_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    tb = traceback.format_exc()
    print(f"[UNHANDLED ERROR] {request.method} {request.url}\n{tb}")
    return JSONResponse(status_code=500, content={"detail": str(exc)})


@app.get("/health")
def health():
    return {"status": "ok", "app": "LMS_DCL"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
