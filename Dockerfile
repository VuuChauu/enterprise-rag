FROM python:3.11-slim AS base

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=1

WORKDIR /app

# backend

FROM base AS backend

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./

RUN python -m pip install torch \
    --index-url https://download.pytorch.org/whl/cpu

RUN python -m pip install -r requirements.txt

RUN python -m pip check

COPY main.py build_index.py ./
COPY src/ ./src/
COPY api/ ./api/
COPY scripts/ ./scripts/

CMD ["python", "-m", "scripts.start_api"]

# frontend

FROM base AS frontend

RUN python -m pip install streamlit httpx requests

COPY streamlit_app.py ./
COPY frontend/ ./frontend/
COPY .streamlit/config.toml ./.streamlit/config.toml

CMD ["python", "-m", "streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]