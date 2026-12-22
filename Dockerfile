FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY backend /app/backend
COPY ai_backend /app/ai_backend
COPY frontend /app/frontend

EXPOSE 3001

CMD ["uvicorn", "maeen_site:app", "--app-dir", "/app/backend", "--host", "0.0.0.0", "--port", "3001"]
