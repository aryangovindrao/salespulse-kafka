# One Python environment, four commands selected in compose.yaml.
FROM python:3.12-slim-bookworm
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 pulse
COPY app/ .
USER pulse
CMD ["python", "pg_worker.py"]
