FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    G1P_HOST=0.0.0.0 \
    G1P_PORT=8081 \
    G1P_MANIFEST=/app/manifest.json

RUN addgroup --system g1p && adduser --system --ingroup g1p g1p

WORKDIR /app

COPY VERSION LICENSE COVENANT.txt README.md pyproject.toml manifest.json ./
COPY g1p ./g1p
COPY docs ./docs

RUN python3 -m pip install --no-cache-dir --no-deps . \
    && mkdir -p /app/logs \
    && chown -R g1p:g1p /app

USER g1p

EXPOSE 8081

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=3).read()"

CMD ["g1p-server"]
