# BurnGuard API. Build: docker build -t woundkit-api .   Run: docker run -p 8000:8000 -e ANTHROPIC_API_KEY=... woundkit-api
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./backend
COPY frontend ./frontend
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn backend.app:app --host 0.0.0.0 --port ${PORT}"]
