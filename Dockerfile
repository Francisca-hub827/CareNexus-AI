FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV STORAGE_DIR=/app/storage EMBEDDING_PROVIDER=openai LLM_PROVIDER=openai COOKIE_SECURE=true ENABLE_PDF_VIEW=false ALLOW_DEMO_IMPORT=false
CMD ["sh","-c","exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
