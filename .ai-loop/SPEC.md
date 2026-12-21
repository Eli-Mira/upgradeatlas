<!-- synthesized_by: gpt-oss-120b from qwen3-coder-480b-a35b-instruct:turbo + zai-glm-4-7:fp4 -->
# UpgradeAtlas — Tight Modernization SPEC  
*Laravel 13 + React + PostgreSQL 16* | Goal: clean, tested, secure, production‑ready internal release  

---  

## 1. Implementation Slices (ordered)

| # | Slice | Primary Outcome | Owner |
|---|-------|-----------------|-------|
| 1 | **Demo‑SKU purge** | No `draft`/`hidden` records appear in public API | Backend |
| 2 | **Core API tests** | PHPUnit coverage of public catalog endpoint | Backend |
| 3 | **Backend hardening** | Validation, rate limiting, security headers | Backend |
| 4 | **Frontend smoke & happy‑path tests** | Vitest/Jest coverage of Catalog page & Advisor flow | Frontend |
| 5 | **UI/UX polish** | Skeleton screens, WCAG 2.1 AA compliance, “no results” messaging | Frontend |
| 6 | **Production config & Docker** | `.env.production`, OpCache, `docker-compose.prod.yml` | DevOps |
| 7 | **Deterministic gate checklist** | One‑click verification before tagging RC | All |

Each slice must complete before the next begins; later slices may depend on artifacts (e.g., tests need the cleaned DB).

---

## 2. Exact Files to Create / Edit  

| Path | Action | Reason |
|------|--------|--------|
| `database/migrations/2025_04_05_remove_demo_skus.php` | **Create** – delete rows where `draft = true OR hidden = true`; add optional seed to insert only real SKUs. | Guarantees clean catalog. |
| `tests/Feature/PublicCatalogTest.php` | **Create** – PHPUnit Feature test: `<GET /api/catalog/public>` returns 200, JSON array, and **no** rows with `draft`/`hidden`. | Core API sanity. |
| `app/Http/Requests/AdvisorRequest.php` | **Create** – Laravel Form Request using rules that require a full SKU pattern (`regex:/^[A-Z0-9-]+$/`). | Double validation (B). |
| `app/Http/Middleware/SecureHeaders.php` | **Create** – sets `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options`. Register in `kernel.php`. | Security headers (B). |
| `app/Http/Kernel.php` | **Edit** – add `throttle:api,60,1` to `api` middleware group for advisor routes. | Rate limiting (B). |
| `config/opcache.ini` | **Create** – enable `opcache.enable=1`, `opcache.preload=/var/www/html/preload.php`. | Production PHP performance. |
| `.env.production.example` | **Edit** – finalized vars (APP_ENV=production, APP_DEBUG=false, DB_CONNECTION=pgsql …). | Deploy config (A). |
| `docker-compose.prod.yml` | **Create** – services: `php-fpm`, `nginx`, `postgres` (persistent volume), `node` (build). Uses same images as dev but with `--production` flags. | Production orchestration (A). |
| `apps/web/src/__tests__/CatalogPage.test.tsx` | **Create** – Vitest + React Testing Library: render `<CatalogPage/>`, mock API, assert SKU list displays, no crashes. | Frontend smoke (A). |
| `apps/web/src/__tests__/AdvisorFlow.test.tsx` | **Create** – happy‑path: search → select → recommendation; uses `msw` mock server. | Core advisor test (B). |
| `apps/web/src/components/Skeleton.tsx` | **Create** – generic skeleton UI used by Catalog & Advisor pages. | UI polish (B). |
| `apps/web/src/services/api.ts` | **Edit** – centralise all `fetch`/`axios` calls, apply **Zod** schemas for response validation. | Validation layer (B). |
| `apps/web/tailwind.config.js` | **Edit** – import visual‑redesign token file `./prototypes/visual-redesign/tailwind.tokens.js`. | Design sync (B). |
| `apps/web/package.json` | **Edit** – add `"test": "vitest"` if missing; add `"lint": "eslint"` script. | Test runner (A). |
| `apps/web/src/App.tsx` | **Edit** – add `<Route path="*"` component=`<ErrorPage/>` for fallback routing. | Fallback (B). |
| `apps/web/src/components/NoResults.tsx` | **Create** – friendly internal‑catalog message. | UX (B). |
| `apps/web/src/components/Accessibility.tsx` | **Create** – wrapper enforcing landmarks (`<nav>`, `<main>`, `<footer>`). | WCAG (B). |

*All new files must be added to version control and referenced in appropriate autoload / test configs.*

---

## 3. Security & Fallback Invariants  

| Invariant | Enforcement Point | Failure Behaviour |
|-----------|-------------------|-------------------|
| **Exact‑SKU** – only full, hyphenated SKU strings accepted | `AdvisorRequest.php` (backend) **and** Zod schema `skuSchema` (frontend) | API returns **422** with `error: "Invalid SKU"`; UI shows toast “Invalid model number”. |
| **No demo rows** – `draft`/`hidden` = false | DB constraint added by migration (`CHECK (draft = false AND hidden = false)`) **and** test assertion in `PublicCatalogTest.php` | If violated, health‑check endpoint returns **500** and CI fails. |
| **Rate limit** – ≤ 60 requests/min per IP on advisor endpoints | Laravel `throttle:api,60,1` middleware | 429 response with JSON `{ "error":"Too many requests" }`. |
| **Secure headers** – HSTS ≥ 6‑months, CSP restricts scripts to own origin | `SecureHeaders` middleware | Missing header → request logged, CI lint fails. |
| **Graceful degradation** – backend exception → generic 503 JSON; frontend shows “System Busy” toast. | Global exception handler (`render()` in `App\Exceptions\Handler`) **and** React Query error UI. | No stack trace exposed, UI remains usable. |
| **Network fallback** – React Query `retry` = 3, `staleTime` = 5 min; uses cached data on repeat failures. | Service layer (`useQuery` options). | UI continues to display last‑known catalog. |
| **Accessibility** – all interactive elements have ARIA labels & keyboard focus visible. | `Accessibility.tsx` wrapper + lint rule `jsx-a11y`. | Lint CI fails; UI test asserts `tab` navigation order. |

---

## 4. Deterministic Test / Build Gates  

Run **exactly** in this order; any failure blocks the release tag.

1. **Fresh DB & Demo purge**  
   ```bash
   php artisan migrate:fresh --seed
   php artisan db:seed --class=RealSkuSeeder   # optional real‑SKU seed
   ```

2. **Backend unit / feature suite**  
   ```bash
   ./vendor/bin/phpunit --testsuite=Feature
   # must contain at least PublicCatalogTest + any Pest security tests
   ```

3. **Frontend unit & integration suite**  
   ```bash
   cd apps/web && npm ci
   npm run test   # runs vitest, exits 0 only if all snapshots & coverage >=80%
   ```

4. **Static analysis & lint**  
   ```bash
   composer lint      # PHPStan / PHPCS
   cd apps/web && npm run lint
   ```

5. **Production asset build**  
   ```bash
   cd apps/web && npm run build   # outputs ./dist
   ls -l dist/ | wc -l   # should be >0
   ```

6. **Docker production boot & health check**  
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   sleep 5
   curl -s http://localhost/api/healthz | grep -q '"status":"ok"'
   ```

7. **Demo‑SKU sanity check (runtime)**  
   ```bash
   php artisan tinker --execute "
   echo DB::table('laptops')->where('draft',true)->count();   # => 0
   echo DB::table('laptops')->where('hidden',true)->count(); # => 0
   "
   ```

8. **Accessibility audit** *(optional but required for CI)*  
   ```bash
   npm exec axe -- ./dist/index.html   # exits non‑zero on WCAG violations
   ```

If **all** steps pass, commit the release candidate and tag:

```bash
git checkout -b release/rc2
git add .
git commit -m "chore: internal RC2 – demo cleanup, core tests, security hardening"
git tag -a v0.2.0-rc2 -m "UpgradeAtlas RC2 – production ready"
git push --follow-tags
```

---

## 5. Roll‑back / Fallback Procedure  

*If any gate fails in CI*:  

1. Re‑run the failing slice locally to capture logs.  
2. Revert the latest migration (`php artisan migrate:rollback`) if DB state is inconsistent.  
3. For container failures, stop prod compose (`docker-compose -f docker-compose.prod.yml down`) and fall back to `docker-compose.yml` (development config).  
4. Notify the team via Slack channel `#upgradeatlas-release` with the error dump; DO NOT promote the tag until the gate is green.

---

## 6. Deliverable Checklist (for the reviewer)

- [ ] Migration file added and applied.  
- [ ] All new/edited files present in repo.  
- [ ] PHPUnit & Vitest suites ≥ 80 % coverage on touched code.  
- [ ] Security middleware active, headers verified.  
- [ ] Skeleton UI visible during API latency.  
- [ ] WCAG 2.1 AA compliance audited (no violations).  
- [ ] `docker-compose.prod.yml` brings up a healthy stack (`/api/healthz` returns ok).  
- [ ] Deterministic gate script runs cleanly on a fresh CI runner.  

---  

**Result:** A single, shippable internal release candidate that removes placeholder data, validates every external input, provides deterministic verification, and respects modern UI/UX and security standards.  

*Prepared by Stage 2C – Spec Synthesizer*
