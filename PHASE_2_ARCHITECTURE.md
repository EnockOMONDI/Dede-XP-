# Phase 2 — Myriad architecture confirmation and Dede mapping

## Decision

Dede will follow the newer Myriad architecture in:

`/Users/djsean/Documents/ChatGPT/MYRIAD PROJECT/myriad travel`

This is the preferred reference because it separates content, enquiries, email delivery, and public website rendering while preserving a single Django project and a single PostgreSQL database.

The older `myriad-live-site` remains useful for legacy business workflows, but its large `users`/`adminside` monolith and synchronous email sending will not be copied by default. The smaller `travel-discovery-app` is an intake form and is not a suitable full-site architecture.

## Verified Myriad structure

```text
config/
  settings.py       environment, database, email, security, static files
  urls.py           public, admin, health, readiness, operations routes
  views.py          infrastructure and operational views

travel/
  models.py         published catalogue and site content
  admin.py          staff content management
  migrations/
  management/

inquiries/
  models.py         enquiries, events, idempotency, rate buckets
  services.py       atomic creation, limits, snapshots, email queueing
  admin.py          staff workflow and status history
  migrations/

notifications/
  models.py         transactional email outbox and worker heartbeat
  services.py       claim, lease, send, retry, fail, requeue
  admin.py          outbox inspection and requeue
  management/

website/
  views.py          public page and form views
  forms.py          public enquiry validation
  urls.py            public website routes
  admin.py           website-specific management

templates/
  website/          public Django templates and partials
  emails/           HTML and plain-text transactional emails

static/
  website/          CSS, JavaScript, images and fonts

tests/
  website, catalogue, enquiries, outbox, settings, concurrency
```

## Dede application mapping

| Myriad boundary | Dede responsibility | Initial scope |
| --- | --- | --- |
| `config` | Project settings, URLs, security, health, readiness, static files | Django configuration and deployment boundaries |
| `travel` | Dede destinations, services, experiences, safari packages, accommodation, itineraries, prices, guides and site content | Confirmed in Phase 3 before models are created |
| `inquiries` | Contact, safari, MICE, student, travel-support and partner enquiries | Atomic persistence and staff status workflow |
| `notifications` | Customer acknowledgement and Dede team notification | Transactional outbox and worker retries |
| `website` | Public Dede pages, template context and forms | Preserve current frontend behavior while moving content out of JavaScript |
| `templates` | Reusable Dede page, email and partial templates | Convert the current single homepage progressively |
| `static` | Existing Dede CSS, JavaScript, local images and fonts | Preserve visual and mobile behavior |
| Django admin | Staff catalogue, publishing and enquiry operations | No public staff API required initially |
| `tests` | Regression, security, form, email and data integrity coverage | Added with each implementation phase |

## Request and enquiry flow

```text
Browser
  -> Django website view/form
  -> CSRF, honeypot, consent, field and date validation
  -> shared IP/email rate limits
  -> atomic inquiry transaction
       -> inquiry record
       -> status event
       -> idempotency record
       -> customer email outbox row
       -> team email outbox row
  -> success response

Worker
  -> claim one leased outbox row
  -> send through Django email backend
  -> mark sent or schedule retry
  -> eventually fail after configured attempts
```

The browser will receive a successful response after the enquiry and email jobs are durably saved. It will not wait for external email provider delivery.

## Email architecture

The Dede implementation will use the Myriad pattern:

- Local development: Django console email backend
- Production: Resend API through `django-anymail` or approved SMTP
- Two independent messages per enquiry:
  - customer acknowledgement
  - Dede team notification
- Five-minute worker leases
- Retry delays of 1, 2, 4, 8 and 16 minutes
- Six-attempt failure threshold unless later approved otherwise
- Stale lease protection so an old worker cannot overwrite a newer result
- Provider message ID, status, attempt count and exception class stored for operations
- Manual admin requeue for failed messages

Actual sender addresses, provider choice and credentials will be supplied later through ignored environment variables. No secrets are copied from Myriad.

## Database architecture

The target database is the existing Supabase PostgreSQL database specified by the owner. Phase 4 will inspect it read-only before any migration is written or applied.

Rules:

1. Connect using `DATABASE_URL` supplied in the environment.
2. Never place Supabase keys in source code.
3. Never run `makemigrations` or `migrate` against the shared database without approval.
4. Inventory existing schemas and table names before creating Dede models.
5. Prevent table and migration collisions with existing Myriad data.
6. Decide whether Dede tables use a clearly isolated namespace or approved shared tables.
7. Preserve existing data and use reversible, reviewed migrations.
8. Use SQLite only for isolated local development where appropriate; PostgreSQL remains the production target.

## Security and operations boundary

The Dede project will carry forward these verified Myriad controls:

- Environment-validated secret key
- Exact production `ALLOWED_HOSTS`
- Explicit CSRF trusted origins
- Secure cookies and HTTPS settings in production
- HSTS and content-type protection in production
- Clickjacking protection
- Bounded request body and field counts
- Server-side form validation
- HMAC-based rate-limit identifiers rather than raw IP storage
- UUID idempotency keys
- Staff-only enquiry management through Django admin
- Health and readiness endpoints
- Separate worker process for email delivery
- No production secrets or database credentials in Git

## Routes and infrastructure

The target routing shape follows Myriad:

```text
/                  public Dede website
/admin/            staff administration
/health/           liveness
/ready/            database/readiness check
/operations/       staff operational dashboard
```

An API endpoint is not required for the first template conversion. If a future frontend interaction needs JSON, it should remain same-origin and be added only after the server-rendered workflow is stable.

## What will not be copied automatically

- Legacy Myriad booking/cart/account workflows
- Legacy synchronous email helpers
- Myriad-specific branding or content
- Myriad database credentials or data
- Legacy Uploadcare or Supabase secrets
- Unapproved Dede claims, testimonials, credentials or external CDN assets

These require separate Dede decisions and evidence before inclusion.

## Phase 2 conclusion

The reference architecture is confirmed. Dede will use the Myriad-style app boundaries and transactional email design, while adapting the catalogue and enquiry models to Dede’s actual services. The next phase is domain-model design; it must happen before Supabase migrations or backend apps are implemented.
