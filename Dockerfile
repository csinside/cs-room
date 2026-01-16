# Stage 1: Build stage
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set the working directory
WORKDIR /app

# 1. FIX: Copy requirements directly into /app
COPY ./requirements.txt .

# 2. FIX: Create a virtual environment (don't use --system if you want to copy it to Stage 2)
RUN uv venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install --no-cache -r requirements.txt


# Stage 2: Runtime stage
FROM python:3.12-slim-bookworm

WORKDIR /app

# 3. FIX: Copy the /opt/venv folder created in the builder
COPY --from=builder /opt/venv /opt/venv
COPY ./app /app/app

# Set the PATH so the container uses the packages in the venv
ENV PATH="/opt/venv/bin:$PATH"

EXPOSE 8000

CMD ["fastapi", "dev","run", "app/main.py", "--port", "8000", "--host", "0.0.0.0"]