# DataForge

DataForge is a data integration and versioning project. Step 1 provides a FastAPI service, a PostgreSQL 16 database, and Alembic migrations.

## Start the backend

Install Docker with the Compose v2 plugin. Run these commands from the repository root on the first startup.

```sh
cp .env.example .env
docker compose up --build -d --wait
docker compose exec api alembic upgrade head
docker compose exec api alembic current
```

Expect `0001_baseline (head)`. The initial revision establishes the migration history in the `alembic_version` table. Future steps add the application tables.

Compose uses a named volume for PostgreSQL. On subsequent starts, keep your existing `.env` and repeat the Compose and migration commands. The sample credentials are for local development. Set your database credentials before the first startup. The API listens on the loopback interface on port 8002 by default. Change `API_PORT` in `.env` if necessary and use the new port in the URLs below.

## Verify the running services

Open [Swagger UI](http://127.0.0.1:8002/docs) to see the available endpoints. Fetch the OpenAPI schema and check both probes from a terminal.

```sh
curl -fsS http://127.0.0.1:8002/openapi.json
curl -fsS http://127.0.0.1:8002/health
curl -fsS http://127.0.0.1:8002/ready
```

`/health` reports `{"status":"ok"}` when the API process responds. Each request to `/ready` executes `SELECT 1` through the application's SQLAlchemy connection. A successful query returns `{"status":"ready"}`. A database connection error returns HTTP 503.

Query the migration record directly in PostgreSQL.

```sh
docker compose exec -T db sh -c 'psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT current_database(), version_num FROM alembic_version"'
```

With the sample settings the row contains `dataforge` and `0001_baseline`.

## Build behind a TLS-inspecting proxy

If the build reports a certificate verification error and your Linux host trusts the proxy through its system CA bundle, run this build from the repository root before the startup commands. This was the extra build command used in the cloud workspace. BuildKit mounts the bundle for the dependency installation step.

```sh
docker build --secret id=pip_ca,src=/etc/ssl/certs/ca-certificates.crt -t dataforge-api ./backend
```

## Stop the services

```sh
docker compose down
```

The database volume persists between runs.
