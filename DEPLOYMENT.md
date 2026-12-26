# G1P production deployment

## Components

- **G1P API:** Python 3.10+ reference implementation, standard-library HTTP server, Docker image exposing port 8081.
- **G1P Console:** React/Vite static application served by an unprivileged Nginx container on port 8080.
- **Integration:** The console calls `GET /health` and `POST /g1p/check`. The API must allow the console's exact HTTPS origin through `G1P_CORS_ORIGINS`.

## API deployment

Build and run:

```bash
docker build -t godfirst-g1p-api:1.0.0 .
docker run --rm -p 8081:8081 \
  -e G1P_HOST=0.0.0.0 \
  -e G1P_PORT=8081 \
  -e G1P_CORS_ORIGINS=https://g1p-console.example.org \
  -e G1P_AUDIT_API_TOKEN="$G1P_AUDIT_API_TOKEN" \
  godfirst-g1p-api:1.0.0
```

Configure the audit token in the hosting platform's secret manager. Do not commit it or put it in the browser console. Terminate TLS at a trusted reverse proxy or platform ingress. Restrict network access to administrative audit endpoints and apply rate limits at the ingress.

The server's CORS policy is deny-by-default. Only exact origins in `G1P_CORS_ORIGINS` receive browser permission. Wildcard origins are ignored. Preflight requests allow GET and POST with Authorization and Content-Type headers.

## Console deployment

See the console repository README. Build with the API's public HTTPS origin:

```bash
docker build \
  --build-arg VITE_G1P_API_BASE_URL=https://g1p-api.example.org \
  -t godfirst-g1p-console:1.0.0 \
  https://github.com/ATphobia22/https-github.com-ATphobia22-godfirst-llm-ml-protocol.git
```

Run the console container on port 8080. Configure the API's CORS allowlist with the exact externally visible console origin.

## Production release gates

Before promotion:

1. Run `make release-check` in the API repository.
2. Build the API Docker image and verify `GET /health` and `GET /ready`.
3. Run the console CI workflow: TypeScript type-check, unit tests, Vite production build, and Docker build.
4. Verify the browser preflight and live `POST /g1p/check` from the deployed console origin.
5. Verify audit endpoints reject missing and incorrect bearer tokens.
6. Complete deployment-specific TLS, ingress rate limiting, log retention, backup, alerting, and rollback configuration.

A passing software test suite does not certify regulatory compliance, hardware safety, or production deployment of an unconfigured hosting account.
