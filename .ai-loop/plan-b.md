<!-- model: zai-glm-4-7:fp4 -->
**Plan B: UI/UX Craft, Security & Reliability (Stage 2B)**

To modernize UpgradeAtlas from a prototype to a shippable Internal Release Candidate, (IRC) this plan focuses on hardening the interaction layer, securing the delivery pipeline, and ensuring structural integrity.

### 1. UI/UX Craft & Accessibility
*   **Synchronize Visual Authority:** Move the `prototypes/visual-redesign` styles into the React build pipeline. Create a shared Tailwind config component to guarantee pixel-perfect parity between the static HTML prototype and the dynamic React app.
*   **Skeleton States & Progressive Loading:** Replace empty states and flickering loaders with **Skeleton Screens** derived from the visual design system. This maintains perceived performance during API latency.
*   **Accessibility (WCAG 2.1 AA):**
    *   Implement semantic HTML5 landmarks (`<nav>`, `<main>`, `<article>`) throughout the React SPA.
    *   Ensure full keyboard navigability for the advisor tool flow and ARIA labels on all dynamic content injected via the Laravel backend.
*   **Search Feedback:** Since the catalog is empty/Internal, implement a "No Results" state that explicitly educates staff users (e.g., "Internal Catalog: Exact SKUs pending approval"), rather than showing a broken UI.

### 2. Security & Reliability Guardrails
*   **Strict Input Sanitization:** Implement **Zod** schemas on the frontend and Laravel **Form Request** validation objects on the backend. This double-validation layer ensures the "Exact-SKU" invariant is never compromised by malformed data (e.g., rejecting partial model numbers).
*   **API Rate Limiting:** Configure Laravel throttle middleware (`throttle:api`) specifically on the advisor endpoints to prevent scraping or brute-force attacks on the staff admin panel.
*   **Secure Headers:** Enable **HTTPS Strict Transport Security (HSTS)** and Content Security Policy (CSP) headers in the Laravel middleware stack to prevent XSS injection, ensuring the safe delivery of the React bundle.

### 3. Edge Cases & Failure Fallbacks
*   **Database Resilience:** Wrap all external API calls (if fetching sources) and DB transactions in robust `try-catch` blocks. If PostgreSQL connects but fails a query (e.g., constraint violation), the React UI must display a generic "System Busy" toast without exposing stack traces.
*   **Network Degradation:** Implement React Query's **retry** mechanism with exponential backoff. If the backend times out, the frontend serves cached data (stale-while-revalidate) where applicable, ensuring the UI never fully crashes during momentary network blips.
*   **Fallback Routing:** Handle "404 Not Found" explicitly within the React Router (`*` wildcard) to redirect users to a custom branded error page, keeping them inside the app experience.

### 4. Clean Code Structure & Testability
*   **Directory Conventions:** Enforce a strict `components/ui` (dumb) vs. `features/` (smart) separation in React. Move all API calls to centralized services (`/services/api.js`) to eliminate fetch logic scattered in components.
*   **Testing Implementation:**
    *   **Frontend:** Add **Vitest** + React Testing Library. Target the advisor flow (Search -> Details -> Recommendation) as the primary "Happy Path" test.
    *   **Backend:** Write **Pest** feature tests asserting that non-staff users cannot access admin routes and that the advisor API rejects invalid SKUs.
*   **Docker Hardening:** Finalize `docker-compose` files to spin up the PostgreSQL 16 instance with persistent volumes, ensuring the "Disposable Database" parity proven earlier is reproducible by any developer.

**Result:** A codebase that matches the high-fidelity prototype, withstands invalid inputs, and is verified by automated tests, ready for internal staff use.
