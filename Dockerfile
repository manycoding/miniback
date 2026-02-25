FROM python:3.14-slim
WORKDIR /app

# requirements.txt lives in repo ROOT (not inside src/)
COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code into src/ package (matches your repo layout)
COPY src/ ./src/

# Important for FastAPI + src/ layout
ENV PYTHONPATH=/app/src

# Production best practice: run with uvicorn directly (no if __name__ needed)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]