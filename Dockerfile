FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git openssh-client && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/mbt
COPY requirements-mcp.txt requirements-semantic.txt ./
ARG EXTRAS=none
RUN case "$EXTRAS" in \
    none) ;; \
    full) python -m pip install --no-cache-dir -r requirements-mcp.txt -r requirements-semantic.txt ;; \
    *) exit 1 ;; esac
COPY AGENTS.md start.py memory.py journal.py recall.py transfer.py remote.py semantic.py workflow.py ./
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
USER 10001:10001
CMD ["python", "start.py", "--help"]
