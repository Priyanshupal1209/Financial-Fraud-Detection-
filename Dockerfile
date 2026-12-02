FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY frontend ./frontend
COPY run.py .

ENV FRAUDGUARD_HOST=0.0.0.0
ENV FRAUDGUARD_PORT=8000

EXPOSE 8000

CMD ["python", "run.py"]
