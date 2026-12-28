FROM oven/bun:1.4.4 AS frontend
WORKDIR /web
COPY web/package.json web/bun.lock ./
RUN bun install --frozen-lockfile
COPY web/ ./
RUN bun --bun run build

FROM python:3.11-slim
ENV VIRTUAL_ENV=/opt/venv PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENV PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY requirements.txt .
RUN python -m venv "$VIRTUAL_ENV" && pip install --no-cache-dir -r requirements.txt
COPY app.py template.json ./
COPY --from=frontend /web/dist ./web/dist
USER 10001
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
