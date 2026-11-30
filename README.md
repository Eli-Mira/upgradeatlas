# UpgradeAtlas

Egypt-first laptop buying and upgrade advisor. A college project that helps users compare exact laptop SKUs, investigate RAM and SSD upgrades, and decide whether upgrading or replacing is better value.

## Architecture

```mermaid
flowchart LR
    subgraph Frontend[Frontend: React + Vite + Tailwind]
        Web[apps/web]
        Proto[prototypes/visual-redesign]
    end

    subgraph Backend[Backend: Laravel 13 + PHP 8.3]
        API[services/api]
    end

    subgraph Database[Database: PostgreSQL 16]
        PG[(upgradeatlas)]
        PGTest[(upgradeatlas_test)]
    end

    Web -- "/api/v1/*" --> API
    Proto -- "/api/v1/*" --> API
    API -- "Eloquent ORM" --> PG
    API -- "Eloquent ORM" --> PGTest
```

## Features

- **Bilingual catalog** — Arabic (RTL) and English (LTR) with locale switch
- **Exact-SKU lookup** — Search by manufacturer part number, not marketing names
- **Upgrade advisor** — Documented RAM and SSD slots, soldered vs. replaceable, compatibility evidence
- **Cost calculator** — User-entered EGP costs for RAM, SSD, installation; compares against replacement laptop
- **Admin API** — Sanctum tokens, role-based access, publication gates, audit trail
- **Data intake** — CSV dry-run with per-row JSON report; commit requires owner permit
- **Verified sources** — Every published fact cites a source URL, date, and reviewer
- **No fabricated data** — Synthetic demo records are labeled; zero live prices or stock claims

## Quick start (Windows)

### Prerequisites

- Docker Desktop
- Node 24+
- PHP 8.3 with pdo_pgsql, openssl, mbstring, fileinfo
- Composer 2.10+

### 1. Database

```bash
docker run -d --name upgradeatlas_pg \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=ua-local-only-disposable \
  -e POSTGRES_DB=postgres \
  -p 127.0.0.1:5434:5432 postgres:16-alpine

docker exec upgradeatlas_pg psql -U postgres -c "CREATE ROLE upgradeatlas_app LOGIN PASSWORD 'ua-dev-change-me'"
docker exec upgradeatlas_pg psql -U postgres -c "CREATE DATABASE upgradeatlas OWNER upgradeatlas_app"
docker exec upgradeatlas_pg psql -U postgres -c "CREATE DATABASE upgradeatlas_test OWNER upgradeatlas_app"
```

### 2. Backend (Laravel)

```bash
cd services/api
cp .env.testing.example .env.testing
composer install
DB_PORT=5434 php artisan migrate --force --env=testing
DB_PORT=5434 php artisan serve --host=127.0.0.1 --port=8000
```

### 3. Frontend (Vite React)

```bash
cd apps/web
npm install
npm run dev
# Opens http://127.0.0.1:5173 (proxies /api to Laravel)
```

### 4. Prototype (visual redesign)

```bash
cd prototypes/visual-redesign
npm install
npm run dev
# Opens http://127.0.0.1:5174
```

## Testing

### Frontend (apps/web)

```bash
cd apps/web
npm test           # Node test runner: cost validation + i18n
npm run lint       # Oxlint
npm run build      # Vite production build
```

### Prototype (prototypes/visual-redesign)

```bash
cd prototypes/visual-redesign
npm test           # Unit tests + TypeScript typecheck
npm run build      # Vite production build
```

### Backend (services/api)

```bash
cd services/api
DB_PORT=5434 php artisan test --env=testing
# Requires PostgreSQL on port 5434 with upgradeatlas_test database
```

## Project structure

```
upgradeatlas/
├── apps/web/                    # Vite + React + Tailwind (API-connected)
├── prototypes/visual-redesign/  # Standalone visual prototype
├── services/api/                # Laravel 13 REST API
│   ├── app/
│   │   ├── Http/Controllers/Api/V1/
│   │   ├── Models/
│   │   ├── Services/
│   │   └── Console/Commands/
│   ├── database/migrations/
│   └── tests/
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── DECISIONS.md
│   ├── TEST_PLAN.md
│   ├── INTAKE_SCHEMA.md
│   └── SKU_SOURCE_APPROVAL.md
├── .env.example
├── LICENSE
└── README.md
```

## License

MIT License — see [LICENSE](LICENSE)

Copyright (c) 2026 Elijah (Eli | إلياس)