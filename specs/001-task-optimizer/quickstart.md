# Quickstart — Local Development

Requirements:
- Docker & Docker Compose
- Python 3.11 (for running local tests and scripts)

Steps:

1. Start services:

```bash
docker-compose up --build
```

2. Run migrations (SQL in `backend/migrations/0001_create_tasks.sql`):

```bash
docker-compose exec db psql -U notlater -d notlater -f /usr/src/app/backend/migrations/0001_create_tasks.sql
```

3. Start backend (if not started by compose) and verify health:

```bash
curl http://localhost:8000/health
```

4. Run tests:

```bash
pip install -r backend/requirements.txt
pytest -q
```

Notes:
- The quickstart is intended for a local homelab or developer machine. For production deployments, replace services with managed Postgres/Redis and secure secrets using environment variables or a secret manager.
