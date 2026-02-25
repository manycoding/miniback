FROM python:3.14-slim
WORKDIR /app

COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy both source AND tests so pytest works inside the container
COPY src/ ./src/
COPY tests/ ./tests/

ENV PYTHONPATH=/app/src

# Production CMD (unchanged)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]