# Rhythm Capture reading service, e.g. for Google Cloud Run.
# Cloud Run sets $PORT; locally:  docker build -t rc-omr . && docker run -p 8080:8080 rc-omr
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080 OMP_NUM_THREADS=2

RUN apt-get update && apt-get install -y --no-install-recommends libglib2.0-0 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    # Download homr's models into the image, so no request waits for them.
    && python -m homr.main --init --no-title
COPY server.py ./

RUN useradd --create-home app
USER app

CMD ["sh", "-c", "exec uvicorn server:app --host 0.0.0.0 --port ${PORT}"]
