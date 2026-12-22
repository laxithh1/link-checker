# Small official Python image
FROM python:3.13-slim

# All app files live in /app inside the container
WORKDIR /app

# Install dependencies first, so Docker can cache this layer when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY app ./app

# Don't run as root inside the container
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000

# Let Docker know whether the app is really working, not just running
HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# 0.0.0.0 so the app can be reached from outside the container.
# --no-access-log: our own middleware already writes one JSON line per request
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
