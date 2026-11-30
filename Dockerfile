# Stintwise pit wall in a container.
#   docker run --rm -p 8000:8000 ghcr.io/ar-karkon/stintwise
#   open http://localhost:8000/pitwall/
# Timing files: mount a folder of Al Kamel CSVs at /data
#   docker run --rm -p 8000:8000 -v "$PWD/data/races:/data" ghcr.io/ar-karkon/stintwise
FROM python:3.12-slim

LABEL org.opencontainers.image.title="Stintwise" \
      org.opencontainers.image.description="AI pit wall for endurance racing teams" \
      org.opencontainers.image.source="https://github.com/ar-karkon/Stintwise" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 STINTWISE_DATA=/data
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir ".[mcp]" \
 && useradd --create-home --uid 10001 stintwise \
 && mkdir -p /data && chown stintwise /data
USER stintwise
VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health')"
CMD ["stintwise", "serve", "--host", "0.0.0.0", "--port", "8000"]
