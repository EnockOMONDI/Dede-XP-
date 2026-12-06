# Dede Expeditions Django migration plan

## Operating rules

- Work happens on the branch `feature/dede-django-migration`.
- The original static frontend remains preserved in `dede expedition website 2026`.
- Each phase ends with a review before the next phase starts.
- No Supabase schema change, production connection, deployment, or real email send occurs without explicit approval.
- Real credentials supplied by the owner are stored only in ignored environment files or hosting environment variables.
- `.env.example` contains names and placeholders only.

## Planned implementation approach

### Phase 1 — Freeze and audit the current Dede frontend

Document the current project structure, pages, routes, header and navigation behavior, mobile menu, JavaScript interactions, CSS design system, image and font assets, hardcoded content, development command, and Git state.

Deliverable: `PHASE_1_AUDIT.md` and a Dede frontend-to-Django conversion map.

### Phase 2 — Confirm the Myriad reference architecture

Use the newer Myriad structure as the primary blueprint: `config`, `travel`, `inquiries`, `notifications`, `website`, `templates`, `static`, and `tests`. Confirm responsibilities, settings, URLs, admin workflows, email outbox, worker behavior, security controls, environment variables, and deployment conventions.

Deliverable: approved Dede-to-Myriad architecture mapping.

### Phase 3 — Define Dede's domain model

Define destinations, safari packages, tours, experiences, services, accommodation, itineraries, pricing, enquiries, contact submissions, testimonials, guides/blog content, hero content, and site settings. Separate database-managed content from static presentation and identify required migrations.

Deliverable: reviewed model and relationship design.

### Phase 4 — Integrate the existing Supabase/PostgreSQL database

Confirm whether Dede will use the existing Myriad Supabase database or an approved separate Supabase database/project. Inspect schemas without overwriting data, identify table and migration conflicts, and connect through `DATABASE_URL` only after approval.

Deliverable: safe database connection and migration strategy.

### Phase 5 — Configure secrets and environments

Use ignored `.env` files locally and hosting environment variables in production. Configure Django secret key, database, Supabase values, email provider, sender addresses, allowed hosts, CSRF origins, and storage credentials without committing secrets.

Deliverable: environment checklist and verified secret handling.

### Phase 6 — Convert the frontend to Django templates

Split the existing page into `base.html`, page templates, and reusable navbar, footer, hero, card, carousel, and enquiry partials. Preserve the current visual design, JavaScript behavior, and mobile menu functionality.

Deliverable: template-based frontend with visual parity.

### Phase 7 — Build Django website views

Create public views for the home page, services, tours, international travel, student travel, corporate/MICE travel, destinations, travel support, contact, and enquiry success pages.

Deliverable: routed Django pages rendering the current Dede experience.

### Phase 8 — Build enquiry and contact backend

Implement Django forms, CSRF, honeypot protection, consent tracking, UUID references, duplicate submission protection, rate limits, status history, admin notes, customer acknowledgement, and internal notifications.

Deliverable: secure, database-backed enquiry workflow.

### Phase 9 — Implement the transactional email outbox

Implement pending, processing, sent, retrying, and failed states; retry delays; lease protection; worker commands; provider IDs; error logging; and admin requeue controls. Use console email locally and the approved provider in production.

Deliverable: reliable asynchronous enquiry email delivery.

### Phase 10 — Build the Django admin

Provide management for destinations, services, packages, experiences, accommodation, itineraries, pricing, enquiries, outbox messages, testimonials, site settings, publishing, SEO, and image alt text.

Deliverable: staff-managed content and operations interface.

### Phase 11 — Test the application

Test system checks, migrations, models, page rendering, desktop/mobile navigation, forms, spam protection, idempotency, rate limiting, email queueing, retries, admin workflows, Supabase connectivity, static assets, and production settings.

Deliverable: test report with known limitations.

### Phase 12 — Prepare deployment

Prepare the web service, email worker, Supabase configuration, static/media handling, health and readiness endpoints, migration procedure, environment checklist, and rollback procedure.

Deliverable: deployment-ready configuration, without deploying until approved.

### Phase 13 — Final approval gate

Provide the final architecture, model diagram, environment checklist, Supabase migration plan, email flow, deployment plan, risks, unresolved decisions, and test results for approval.

## Approval gates

The next phase starts only after the owner reviews the completed phase and explicitly authorizes continuation.

## Current status

- Phase 1: complete — frontend audit and conversion map
- Phase 2: complete — Myriad architecture confirmed and mapped to Dede
- Phase 3: complete — Dede domain-model design
- Phase 4: awaiting approval — read-only Supabase schema inspection and compatibility planning
