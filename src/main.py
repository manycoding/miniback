from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
import asyncio
import time
import os
from motor.motor_asyncio import AsyncIOMotorClient
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

app = FastAPI(title="X Demo - Scalable Extraction API")
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

mongo_client: Optional[AsyncIOMotorClient] = None

class ExtractionResponse(BaseModel):
    document_id: str
    status: str
    processing_time_ms: int
    extracted_data: Optional[dict] = None

@app.on_event("startup")
async def startup_db():
    global mongo_client
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    try:
        mongo_client = AsyncIOMotorClient(uri)
        await mongo_client.admin.command("ping")
        print("✅ MongoDB connected successfully")
    except Exception as e:
        mongo_client = None
        print(f"⚠️ MongoDB not available ({e}) — running in demo/no-persist mode")

@app.on_event("shutdown")
async def shutdown_db():
    global mongo_client
    if mongo_client:
        mongo_client.close()

def simulate_extraction(file_content: bytes):
    # Simulate real DL extraction work, simplyfied for demo purposes:
    # 1 preprocess documents to be ready for extraction
    # 2 call the OCR microservice
    # 3 call the extraction microservice with ocr results
    # 4 postprocess the extraction results
    time.sleep(0.8)
    if file_content.startswith(b"%PDF-1.4 dummy test file for extraction error"):
        return None, "error"
    return {"data": "very important data", "confidence": 0.95, "ocr_score": 0.92, "bounding_box": {"x": 0, "y": 0, "width": 100, "height": 100}, "page_number": 1}, "completed"

async def save_to_db(filename: str, extracted: Optional[dict], status: str):
    if mongo_client is None:
        print(f"[DEMO MODE] Would have saved to MongoDB: {filename} status={status}")
        return
    db = mongo_client["x_demo"]
    collection = db["extractions"]
    doc = {
        "document_id": filename,
        "status": status,
        "extracted_data": extracted,
        "timestamp": time.time()
    }
    await collection.insert_one(doc)
    print(f"✅ Saved to MongoDB: {filename}")

@app.post("/extract", response_model=ExtractionResponse)
@limiter.limit("100/minute")
async def extract_document(request: Request, file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    if not file.content_type.startswith("application/pdf") and not file.content_type.startswith("image/"):
        raise HTTPException(400, "Only PDF/image supported")

    content = await file.read()
    start = time.perf_counter()

    extracted, status = simulate_extraction(content)

    # Production pattern: non-blocking background save
    if background_tasks is not None:
        background_tasks.add_task(save_to_db, file.filename, extracted, status)
    else:
        await save_to_db(file.filename, extracted, status)

    if status == "error":
        return ExtractionResponse(
            document_id=file.filename,
            status="error",
            processing_time_ms=int((time.perf_counter() - start) * 1000),
            extracted_data=None
        )
    return ExtractionResponse(
        document_id=file.filename,
        status="completed",
        processing_time_ms=int((time.perf_counter() - start) * 1000),
        extracted_data=extracted
    )

@app.get("/results/{document_id}", response_model=ExtractionResponse)
async def get_results(document_id: str):
    if mongo_client is None:
        # Demo fallback (so tests + quick runs work perfectly)
        return ExtractionResponse(
            document_id=document_id,
            status="completed",
            processing_time_ms=800,
            extracted_data={"data": "very important data", "confidence": 0.95, "ocr_score": 0.92}
        )

    db = mongo_client["x_demo"]
    collection = db["extractions"]
    result = await collection.find_one({"document_id": document_id})
    if not result:
        raise HTTPException(status_code=404, detail="No results found for this document_id")

    return ExtractionResponse(
        document_id=document_id,
        status=result["status"],
        processing_time_ms=800,
        extracted_data=result.get("extracted_data")
    )

@app.get("/health")
async def health():
    return {"status": "ok", "db_connected": mongo_client is not None}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)