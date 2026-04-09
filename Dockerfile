FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN pip install --no-cache-dir -e .

ENV LOG_LEVEL=INFO
ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["nikkai"]
CMD ["--help"]
