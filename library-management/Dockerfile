FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=run.py

WORKDIR /app

# Install runtime dependencies (strip pytest-playwright browser test runner)
COPY requirements.txt .
RUN grep -v "^pytest-playwright" requirements.txt > runtime-requirements.txt && \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r runtime-requirements.txt && \
    rm runtime-requirements.txt

COPY . .

EXPOSE 5000

CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]