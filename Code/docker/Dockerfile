# FixAssist orchestrator (shadow + intake loop).
# Chỉ đóng gói engine fixassist; KHÔNG bake deps của demo-service.
# Sandbox service + python chạy test của service được MOUNT từ host lúc run (xem docker/README).
FROM python:3.12-slim

# git: cần cho worktree B/S/G + clone/push sandbox. ca-certificates: TLS tới gitlab.example.com & GreenNode.
RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates openssh-client \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Cài deps trước (cache layer), rồi mới copy code.
COPY pyproject.toml README.md ./
COPY fixassist ./fixassist
COPY prompts ./prompts
COPY scripts ./scripts
COPY tests ./tests
RUN pip install --no-cache-dir -e ".[agentic,ci,dev]"

COPY docker/entrypoint.sh /app/docker/entrypoint.sh
RUN chmod +x /app/docker/entrypoint.sh

# configs/ và .env KHÔNG bake vào image (bí mật + đường dẫn host) → mount lúc run.
# Biến điều khiển vòng lặp (ghi đè bằng -e khi docker run):
ENV LOOP_SLEEP=120 \
    GITLAB_URL=https://gitlab.example.com \
    PROJECT=grp/app \
    TARGET=dev \
    FIX_CONFIG=configs/app_fix.yaml \
    SHADOW_CONFIG=configs/app_shadow.yaml

ENTRYPOINT ["/app/docker/entrypoint.sh"]
