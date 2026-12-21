<!-- model: meta-llama-3-3-70b-instruct:turbo -->
# Context Brief: UpgradeAtlas Modernization
## Overview
UpgradeAtlas is a laptop buying and upgrade advisor application, built with a React frontend, Laravel 13 backend, and PostgreSQL 16 database. The application is currently in an internal release candidate state, with a public catalog intentionally empty until exact SKUs and sources are approved.

## Current Architecture
The application consists of the following components:

* Frontend: React + JavaScript + HTML5/CSS3 + Tailwind CSS, with a preserved API-connected application under `apps/web`
* Backend: PHP 8.3+ / Laravel 13
* Database: PostgreSQL 16
* Development: Git, GitHub, Docker

The authoritative implementation of the current frontend design is `prototypes/visual-redesign/index.html` and its imported modules.

## Bottlenecks/Gaps
The current application has the following bottlenecks and gaps:

* **Lack of core API and frontend tests**: The application lacks comprehensive tests for the API and frontend, making it difficult to ensure the application's stability and reliability.
* **Demo placeholders**: The public catalog is intentionally empty, with only synthetic demo data (2 draft and hidden SKUs) until exact SKUs and sources are approved.
* **Insufficient deployment readiness**: The application is not yet ready for production rollout, with manual intake readiness and browser-verified frontend integration still to be completed.

## Existing Tests/Gates
The application has the following existing tests and gates:

* **Browser-verified frontend integration**: The frontend integration has been verified through browser testing.
* **Schema bootstrap/parity**: The schema bootstrap and parity have been proven on a disposable database.
* **Publication gates**: The publication gates are complete.
* **Staff admin API**: The staff admin API is complete.
* **Manual intake readiness**: The manual intake readiness is complete.

## Non-Negotiable Invariants
The following invariants are non-negotiable:

* **Exact-SKU laptop buying and upgrade advisor**: The application must remain an exact-SKU laptop buying and upgrade advisor.
* **Approved stack**: The application must continue to use the approved stack: React + JavaScript + HTML5/CSS3 + Tailwind CSS for the frontend, PHP 8.3+ / Laravel 13 for the backend, and PostgreSQL 16 for the database.
* **Egypt-first focus**: The application must remain focused on the Egyptian market.
* **Internal release candidate state**: The application must remain in an internal release candidate state until exact SKUs and sources are approved and the public catalog is populated.
