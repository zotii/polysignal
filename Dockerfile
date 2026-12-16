FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY polysignal ./polysignal

RUN mkdir -p /app/data

ENV PYTHONUNBUFFERED=1
CMD ["python", "main.py"]
