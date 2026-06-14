FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml requirements.txt README.MD ./
COPY src ./src

RUN pip install --no-cache-dir .

COPY config.example.yaml /app/config.yaml
COPY data /app/data

CMD ["crypto-radar", "run", "--config", "/app/config.yaml"]
