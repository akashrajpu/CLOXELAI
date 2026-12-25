FROM node:18 AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

WORKDIR /app/cb3d_runtime
RUN npm init -y && npm install three@0.187.0 puppeteer-core

FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    ffmpeg \
    libfreetype6 \
    flac \
    chromium \
    chromium-driver \
    fonts-lohit-deva \
    fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

ENV PUPPETEER_SKIP_DOWNLOAD=true

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

COPY --from=frontend-builder /usr/local/bin/node /usr/local/bin/node
COPY --from=frontend-builder /app/cb3d_runtime /app/cb3d_runtime
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

EXPOSE 8000

CMD sh -c "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"
