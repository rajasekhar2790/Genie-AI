FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/backend
WORKDIR /app
COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd --uid 10001 --create-home genie
COPY backend /app/backend
COPY manifest /app/manifest
COPY skills /app/skills
RUN mkdir -p /data && chown -R genie:genie /data
USER genie
EXPOSE 8000
CMD ["uvicorn", "genie.main:app", "--app-dir", "/app/backend", "--host", "0.0.0.0", "--port", "8000"]
