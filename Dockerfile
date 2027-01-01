FROM node:22-alpine AS frontend-build
WORKDIR /web
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
ENV KOA_RUNTIME=onnx KOA_WEIGHTS=app/weights/best.onnx KOA_INTRA_OP_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
COPY requirements-deploy.txt ./
RUN pip install --no-cache-dir -r requirements-deploy.txt
COPY backend/ ./backend/
COPY database/ ./database/
COPY src/ ./src/
COPY app/ ./app/
COPY --from=frontend-build /web/dist ./frontend/dist
COPY .env.example ./
EXPOSE 8000
CMD ["uvicorn", "backend.server:app", "--host", "0.0.0.0", "--port", "8000"]
