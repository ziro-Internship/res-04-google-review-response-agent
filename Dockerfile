
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000 10000

ENV BACKEND_API_URL=http://127.0.0.1:8000

CMD ["sh", "-c", "uvicorn app.api:app --host 127.0.0.1 --port 8000 & exec streamlit run app/dashboard.py --server.address=0.0.0.0 --server.port=${PORT:-10000} --server.headless=true"]
