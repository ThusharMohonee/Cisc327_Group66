# Library Management System - Flask app (CISC 327 Assignment 4)
FROM python:3.11-slim

# No .pyc files, unbuffered logs so Flask output shows in `docker run`
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so this layer is cached between code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only what the app needs to run
COPY run.py notification_service.py ./
COPY app ./app

EXPOSE 5000

# Listen on all interfaces so the app is reachable from outside the container
CMD ["flask", "--app", "run", "run", "--host=0.0.0.0", "--port=5000"]
