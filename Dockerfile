FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt \
    && useradd --system --no-create-home appuser

COPY api/ ./api/
COPY src/ ./src/
COPY frontend/ ./frontend/
COPY artifacts/model.joblib artifacts/threshold.json ./artifacts/

USER appuser
EXPOSE 8000
# Expand the hosting port at runtime and let Uvicorn receive shutdown signals.
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
