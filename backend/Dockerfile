# Backend image: FastAPI served by uvicorn
FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (cached layer if requirements do not change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
