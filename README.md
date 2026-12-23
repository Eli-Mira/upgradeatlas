# UpgradeAtlas

Exact-SKU laptop research and upgrade-versus-replacement cost advisor built for buyers in Egypt.

Stack:
- Frontend: React, JavaScript, HTML5/CSS3, Tailwind CSS
- Backend: PHP 8.3+ / Laravel 13
- Database: PostgreSQL 16
- Tooling: Git, GitHub Actions, Docker

See `docs/PRD.md`, `docs/ARCHITECTURE.md`, and `docs/DECISIONS.md`.

## Frontend structure

- `prototypes/visual-redesign/` holds the reference visual design build (`npm run dev` on `http://127.0.0.1:5174`). See `prototypes/visual-redesign/FRONTEND_ARCHITECTURE.md`.
- `apps/web/` holds the API-connected React frontend (`npm run dev` on `http://127.0.0.1:5173`, proxying `/api` to Laravel or using `VITE_API_BASE`).

Status (internal release candidate): publication gates, staff admin API, manual intake validation, and frontend integration are implemented against a disposable PostgreSQL database. The public catalog stays intentionally empty (0 published SKUs; 2 draft/hidden test records) until sourced SKUs are approved via `docs/SKU_SOURCE_APPROVAL.md`.

## Local development (Windows)

Prerequisites: PHP 8.3 (+pdo_pgsql, openssl, mbstring, fileinfo), Composer 2.10+, Node 24, Docker Desktop for the disposable PostgreSQL.

1. Isolated disposable database (project-owned, never shared with other projects):

```bash
docker run -d --name upgradeatlas_pg -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=ua-local-only-disposable -e POSTGRES_DB=postgres -p 127.0.0.1:5434:5432 postgres:16-alpine
docker exec upgradeatlas_pg psql -U postgres -c "CREATE ROLE upgradeatlas_app LOGIN PASSWORD 'ua-dev-change-me'"
docker exec upgradeatlas_pg psql -U postgres -c "CREATE DATABASE upgradeatlas OWNER upgradeatlas_app"
docker exec upgradeatlas_pg psql -U postgres -c "CREATE DATABASE upgradeatlas_test OWNER upgradeatlas_app"
cd services/api && DB_PORT=5434 php artisan migrate --force
```

2. API: from `services/api`, `DB_PORT=5434 php artisan serve --host=127.0.0.1 --port=8000`.
3. Frontend: from `apps/web`, `npm run dev` → `http://127.0.0.1:5173` (Vite proxies `/api` to Laravel).
4. Backend tests (fail-closed to `upgradeatlas_test` per D16): from `services/api`, `DB_PORT=5434 php artisan test`.
5. Frontend checks: from `apps/web`, `npm test`, `npm run lint`, `npm run build`. Prototype: from `prototypes/visual-redesign`, `npm test` and `npm run build`.
6. Synthetic demo walkthrough (guest + staff flows): `docs/DEMO_SCRIPT.md`.
7. Data intake (dry-run first): `php artisan laptops:intake <file>` — see `docs/INTAKE_SCHEMA.md`. Real ingestion requires the owner permit in `docs/SKU_SOURCE_APPROVAL.md`.

The calculator needs no paid services, AI keys or new runtime dependencies. See `docs/COST_CALCULATOR.md` for its contract, evidence, limitations and browser-check instructions.
