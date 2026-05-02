FROM python:3.11-slim

WORKDIR /app

COPY student-backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY student-backend /app/student-backend

RUN mkdir -p /app/data/memory

WORKDIR /app/student-backend

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
