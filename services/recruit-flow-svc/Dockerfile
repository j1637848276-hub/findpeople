FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app

COPY pyproject.toml uv.lock ./
COPY services/_shared ./services/_shared
COPY services/recruit-flow-svc ./services/recruit-flow-svc

RUN uv sync --frozen --no-dev

ENV PYTHONPATH=/app:/app/services/recruit-flow-svc/src
ENV TEMPORAL_ADDRESS=temporal:7233
ENV TEMPORAL_NAMESPACE=recruit
ENV TEMPORAL_TASK_QUEUE=recruit-flow-local

CMD ["uv", "run", "python", "services/recruit-flow-svc/src/recruit_flow_svc/main.py"]
