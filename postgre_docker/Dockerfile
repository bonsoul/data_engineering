FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY load_trips.py .
RUN uv sync --script load_trips.py
CMD ["uv", "run", "load_trips.py"]