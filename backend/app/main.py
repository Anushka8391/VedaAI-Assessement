import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.middleware import LimitBodySize
from app.routes.process import router as process_router
from app.services.document_processing import MAX_FILE_BYTES

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

app = FastAPI(title="VedaAI Assessment API", version="1.0.0")
# Two files plus 1 MB for the multipart wrapping. Added first so CORS headers wrap its replies.
app.add_middleware(LimitBodySize, max_bytes=2 * MAX_FILE_BYTES + 1024 * 1024)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(process_router, prefix="/api")
# Vercel forwards /svc/api/* to this service with the path unchanged.
app.include_router(process_router, prefix="/svc/api", include_in_schema=False)


@app.get("/svc/api/health", include_in_schema=False)
@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
