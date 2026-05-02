FROM python:3.11-slim

WORKDIR /app

COPY student-backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app/database /app/student-backend/app/database
COPY backend/app/llm_client.py /app/student-backend/app/llm_client.py
COPY backend/app/config.py /app/student-backend/app/config.py
COPY backend/app/rag /app/student-backend/app/rag
COPY backend/app/tools /app/student-backend/app/tools
COPY student-backend /app/student-backend

RUN mkdir -p /app/data/memory

WORKDIR /app/student-backend

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
