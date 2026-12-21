<!-- model: qwen3-coder-480b-a35b-instruct:turbo -->
**Plan A: Tight Modernization for UpgradeAtlas – Core Testing, Demo Cleanup, Deployment Readiness**

---

### 🎯 Objective  
Deliver a clean, test-covered, deploy-ready internal release of UpgradeAtlas by removing demo artifacts, introducing essential API and frontend tests, and ensuring deterministic verification.

---

## ✅ Scope Summary

| Area | Action |
|------|--------|
| **Testing** | Add core PHPUnit API tests and Jest frontend smoke tests |
| **Cleanup** | Eliminate placeholder SKUs (`draft` or `hidden`) from public catalog |
| **Deployment** | Finalize `.env.production`, optimize Laravel config caching, add deploy-ready Docker Compose override |

---

## 🔧 Key Changes & Files

### 1. **API Test Coverage**
Add minimal but meaningful PHPUnit-based feature tests for critical endpoints:
```bash
tests/Feature/PublicCatalogTest.php
```
✅ Test `/api/catalog/public` returns real SKUs only (no drafts)

🔧 Commands:
```bash
php artisan test --filter PublicCatalogTest
```

---

### 2. **Frontend Smoke Tests**
Add Jest unit/integration tests using `react-testing-library`:
```bash
apps/web/src/__tests__/CatalogPage.test.tsx
```
✅ Ensure component renders without crashing and displays fetched laptops

🔧 Commands:
```bash
cd apps/web && npm run test
```

---

### 3. **Remove Demo Placeholders**
Purge all dummy SKUs marked as `draft = true OR hidden = true`.

📁 DB Migration Cleanup:
```bash
database/migrations/2025_04_05_remove_demo_skus.php
```
🔧 Command:
```bash
php artisan migrate:fresh --seed
```

---

### 4. **Finalize Deploy Configurations**

#### Backend:
Update `.env.production.example` with final values:
```dotenv
APP_ENV=production
APP_DEBUG=false
DB_CONNECTION=pgsql
DB_HOST=db
DB_PORT=5432
```

Enable opcache and preloading:
🔧 File:
```bash
config/opcache.ini
```

🔧 Commands:
```bash
php artisan config:clear
php artisan config:cache
```

#### Frontend:
Build static assets with production flags:
🔧 Command:
```bash
cd apps/web && npm run build
```

---

### 5. **Docker Production Override**
Add optimized Docker setup:
📁 New file:
```bash
docker-compose.prod.yml
```
Includes Nginx reverse proxy, PHP-FPM tuning, Postgres persistence volume.

🔧 Verification:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

---

## ⚙️ Deterministic Verification Steps

Run this checklist before tagging internal RC2:

```bash
# 1. Run full test suite
./vendor/bin/phpunit
cd apps/web && npm run test

# 2. Check no draft/hidden SKUs in DB
php artisan tinker
>>> DB::table('laptops')->where('status', 'draft')->count(); // should be 0
>>> DB::table('laptops')->where('visibility', 'hidden')->count(); // should be 0

# 3. Confirm production asset build exists
ls -la apps/web/dist/

# 4. Validate containerized prod boot
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml up -d
curl http://localhost/api/healthz # expect {"status":"ok"}
```

---

## 📁 Exact Files Touched (Delta List)

| Path | Purpose |
|------|---------|
| `tests/Feature/PublicCatalogTest.php` | PHPUnit API endpoint validation |
| `apps/web/src/__tests__/CatalogPage.test.tsx` | Jest smoke test for UI rendering |
| `database/migrations/2025_04_05_remove_demo_skus.php` | Remove draft/hidden entries |
| `.env.production.example` | Finalized environment variables |
| `config/opcache.ini` | Enable OPcache + preload |
| `docker-compose.prod.yml` | Production-grade container orchestration |
| `apps/web/package.json` | Add `test` script if missing |

---

## 🚀 Outcome

By completing these steps, we deliver:
- ✅ A tested backend/frontend core surface
- ❌ No more placeholder/demo SKUs visible publicly
- ☑️ One deterministic command sequence for deployment readiness verification
- 🇪🇬 Maintains Egypt-first SKU-level advisory model

Ready for stakeholder approval once real SKUs are onboarded.
