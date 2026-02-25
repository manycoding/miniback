from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
import asyncio
import time
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

app = FastAPI(title="X Demo - Scalable Extraction API")
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

class ExtractionResponse(BaseModel):
    document_id: str
    status: str
    processing_time_ms: int
    extracted_data: Optional[dict] = None

def simulate_extraction(file_content: bytes):
    # Simulate real DL extraction work, simplyfied for demo purposes:
    # 1 preprocess documents to be ready for extraction
    # 2 call the OCR microservice
    # 3 call the extraction microservice with ocr results
    # 4 postprocess the extraction results
    time.sleep(0.8)  # ~800ms like my 3s/page target but faster for demo
    if file_content.startswith(b"%PDF-1.4 dummy test file for extraction error"):
        return None, "error"
    return {"data": "very important data", "confidence": 0.95, "ocr_score": 0.92, "bounding_box": {"x": 0, "y": 0, "width": 100, "height": 100}, "page_number": 1}, "completed"

def save_to_db(filename: str, extracted: str, status: str):
    # Save the extraction results to the database
    pass

@app.post("/extract", response_model=ExtractionResponse)
@limiter.limit("5/minute")
async def extract_document(request: Request, file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    if not file.content_type.startswith("application/pdf") and not file.content_type.startswith("image/"):
        raise HTTPException(400, "Only PDF/image supported")

    content = await file.read()
    start = time.perf_counter()

    # Fire-and-forget style (real prod uses a queue)
    extracted, status = simulate_extraction(content)

    save_to_db(file.filename, extracted, status)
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

@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)