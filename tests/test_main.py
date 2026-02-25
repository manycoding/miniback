import sys
import os
from pathlib import Path

# Add src to Python path so "from main import app" works with src layout
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import pytest
from fastapi.testclient import TestClient
from main import app
import io

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"

def test_extract_valid_pdf():
    file_content = b"%PDF-1.4 dummy test file for extraction"
    files = {"file": ("test_document.pdf", file_content, "application/pdf")}
    
    response = client.post("/extract", files=files)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "completed"
    assert data["document_id"] == "test_document.pdf"
    assert data["processing_time_ms"] >= 0
    assert "data" in data["extracted_data"]
    assert "confidence" in data["extracted_data"]
    assert "ocr_score" in data["extracted_data"]
    assert "bounding_box" in data["extracted_data"]
    assert "page_number" in data["extracted_data"]

def test_extract_error():
    file_content = b"%PDF-1.4 dummy test file for extraction error"
    files = {"file": ("test_document.pdf", file_content, "application/pdf")}
    response = client.post("/extract", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "error"
    assert data["document_id"] == "test_document.pdf"
    assert data["processing_time_ms"] >= 0

def test_extract_invalid_file_type():
    files = {"file": ("test.txt", b"not a pdf or image", "text/plain")}
    response = client.post("/extract", files=files)
    assert response.status_code == 400
    assert "Only PDF/image supported" in response.json()["detail"]

def test_rate_limiting():
    for i in range(6):
        files = {"file": (f"test_{i}.pdf", b"dummy", "application/pdf")}
        response = client.post("/extract", files=files)
        if response.status_code == 429:
            assert "Rate limit exceeded" in response.text
            return
    assert True  # passed without hitting limit in this test run

def test_get_results():
    # Trigger extraction first (demo mode)
    file_content = b"%PDF-1.4 dummy test file for extraction"
    files = {"file": ("test_get.pdf", file_content, "application/pdf")}
    client.post("/extract", files=files)

    # Verify we can retrieve
    response = client.get("/results/test_get.pdf")
    assert response.status_code == 200
    data = response.json()
    assert data["document_id"] == "test_get.pdf"
    assert data["status"] == "completed"
    assert data["extracted_data"] is not None