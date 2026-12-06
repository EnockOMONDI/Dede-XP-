# Phase 3 — Dede domain model and database relationships

## Purpose

This is the proposed Dede schema before implementation. It adapts the audited Myriad catalogue and enquiry models to Dede’s current services and homepage content. No models, migrations, Supabase connections, or database writes were created in this phase.

## Design principles

- Keep the Myriad app boundaries intact.
- Store business content in PostgreSQL rather than embedding it in JavaScript.
- Keep public content unpublished until reviewed by staff.
- Preserve submitted enquiry details through immutable snapshots.
- Protect referenced catalogue records from accidental deletion.
- Use plain text editorial fields initially; render them safely in templates.
- Store approved image URLs and alt text rather than writing uploads to ephemeral hosting storage.
- Avoid booking, payment, customer accounts, or CRM complexity until explicitly required.

## Proposed application ownership

```text
travel/
  SiteSettings
  HeroSlide
  ServiceLine
  Service
  Experience
  Destination
  Accommodation
  Package
  PackagePrice
  ItineraryDay
  Departure
  Article
  FAQ
  Testimonial

inquiries/
  Inquiry
  InquiryEvent
  SubmissionKey
  RateBucket

notifications/
  OutboxMessage
  WorkerHeartbeat

website/
  no primary catalogue tables initially
  public views, forms, template context and page composition
```

## Catalogue and site content models

### `SiteSettings`

Singleton business profile used by the header, footer, contact blocks and emails.

Proposed fields:

- business name
- tagline
- logo URL and alt text
- primary email
- phone
- WhatsApp number
- physical address
- support hours
- about text
- social profile URLs
- default SEO title and description

Only one row is allowed. The existing supplied logo and approved contact details remain authoritative until Dede confirms replacements.

### `HeroSlide`

The current JavaScript contains three homepage slides, so hero content should not remain hardcoded.

Proposed fields:

- title
- accent title
- body text
- image URL
- image alt text
- primary button label and URL
- secondary button label and URL
- display order
- published flag
- active date range, optional

Publishing requires image alt text when an image is present. URLs will be validated as approved internal routes or approved external links during admin review.

### `ServiceLine`

Top-level Dede business areas represented by the current homepage:

- MICE and Events
- Experiential Safaris
- Logistics and Travel Support
- Kenya Getaways

Fields follow the Myriad content base: title, slug, summary, description, image, SEO metadata, published flag, featured flag, and sort order.

### `Service`

Specific services underneath a service line. Examples include:

- Corporate Meetings
- Incentive Travel
- Conferences
- Events and Exhibitions
- Ground Transport and Logistics
- Airport Meet and Assist
- Travel Documents and Visas

Relationships:

```text
ServiceLine 1 --- many Service
Service many --- many Package
Service 1 --- many FAQ (optional)
```

### `Experience`

Curated safari and travel experiences independent of operational services. Examples include:

- Dede Signature Experiences
- Kenya Family Safaris
- Romantic and Celebration Safaris
- Senior-Friendly Safaris
- The Human Story Safari
- Kenya Women’s Expedition

Experiences may be associated with destinations, packages, and service lines. They remain separately editable so Dede can promote an experience without creating a full bookable package.

### `Destination`

Hierarchical locations for Kenya and future international trips.

Proposed fields:

- title
- slug
- country
- parent destination
- summary and description
- image URL and alt text
- SEO metadata
- published and featured flags
- display order

The parent relationship must reject cycles. Deletion should be protected where packages, accommodation, articles, or enquiries refer to the destination.

### `Accommodation`

The Myriad reference calls this `Hotel`; Dede’s broader safari vocabulary is better represented by `Accommodation`.

Proposed fields:

- destination
- title and slug
- summary and description
- image URL and alt text
- address
- accommodation type
- amenities, one per line
- star rating, optional
- published and featured flags

Accommodation may be linked to packages and referenced by enquiries. Deletion is protected when it has enquiry or package references.

### `Package`

An itinerary/product that can be promoted as a safari, getaway, corporate programme, student trip, or other structured journey.

Proposed fields:

- title and slug
- destination
- package type
- summary and description
- image URL and alt text
- duration days and nights
- inclusions
- exclusions
- highlights
- featured flag
- published flag
- SEO metadata
- optional flexible-payment flag and notes, only after terms are confirmed

Relationships:

```text
Destination 1 --- many Package
Package many --- many Service
Package many --- many Experience
Package many --- many Accommodation
Package 1 --- many PackagePrice
Package 1 --- many ItineraryDay
Package 1 --- many Departure
Package 1 --- many Inquiry (protected reference)
```

### `PackagePrice`

Optional structured price rows, following Myriad’s explicit currency model.

Proposed fields:

- package
- market: resident, non-resident, all
- currency: KES, USD, EUR, GBP
- amount
- pricing basis
- valid from and until
- active flag

No price means “enquire”; the site must never invent a price. Different currencies must never be added together.

### `ItineraryDay`

Structured day-by-day content for packages.

Proposed fields:

- package
- day number
- title
- description
- meals
- optional destination or accommodation reference later

Constraints:

- one row per package/day
- day number starts at one
- day number cannot exceed package duration

### `Departure`

Optional fixed-date availability for joining safaris and group trips.

Proposed fields:

- package
- start date
- end date
- availability: available, limited, sold out
- notes
- published flag

This supports the existing “Joining Safaris” concept without creating a booking engine.

### `Article`, `FAQ`, and `Testimonial`

- `Article`: travel guides and blog content, optionally linked to a destination.
- `FAQ`: reusable questions, optionally linked to a service.
- `Testimonial`: quotation, display name, source URL, publication permission, and published flag.

Testimonials cannot be published until permission is confirmed. The current testimonials in JavaScript must be reviewed before importing.

## Enquiry model

### `Inquiry`

One unified enquiry model, following Myriad’s safer design instead of separate tables for every form.

Proposed enquiry types:

- general
- safari/package
- MICE/corporate
- event/conference
- student travel
- travel support
- travel-agent partnership
- destination or accommodation

Core fields:

- UUID reference
- enquiry type
- full name
- email
- phone
- company, school, NGO, or organisation
- message
- selected package, experience, service, or destination, optional
- immutable selection snapshot JSON
- origin
- destination
- start date and end date
- adults, children, rooms, optional
- budget, optional
- privacy consent and consent version
- status
- assigned staff member
- internal notes
- created and updated timestamps

Statuses:

```text
new -> contacted -> quoted -> won -> closed
                    \-> spam
```

The exact status transitions will be enforced in admin/service logic during implementation.

### Supporting enquiry records

- `InquiryEvent`: status history, actor, previous status, new status, timestamp.
- `SubmissionKey`: UUID idempotency key, payload fingerprint, and one-to-one enquiry link.
- `RateBucket`: HMAC-based client/email rate counters using fixed time windows.

### Enquiry relationships

```text
User 1 --- many assigned Inquiry
Inquiry 1 --- many InquiryEvent
Inquiry 0..1 --- 1 SubmissionKey
Package 1 --- many Inquiry (protected)
Experience 1 --- many Inquiry (protected)
Service 1 --- many Inquiry (protected)
Destination 1 --- many Inquiry (protected)
Accommodation 1 --- many Inquiry (protected)
```

The enquiry stores a selection snapshot so later title or slug changes do not rewrite what the customer submitted.

## Email outbox model

`notifications.OutboxMessage` will follow Myriad’s transactional outbox design.

Proposed fields:

- purpose
- enquiry reference
- recipient
- subject
- HTML body
- plain-text body
- reply-to
- status
- attempt count
- available-at timestamp
- lease token and lease expiry
- provider message ID
- last exception class
- sent timestamp
- created and updated timestamps

Each enquiry creates exactly two messages: customer acknowledgement and internal team notification. They are persisted in the same database transaction as the enquiry.

## Deferred models and features

These are intentionally outside the first Dede schema:

- customer accounts
- cart and checkout
- payments
- booking inventory
- reservations
- supplier portal
- CRM pipeline beyond enquiry status
- newsletter subscription automation
- online visa application workflow
- media upload management

The footer newsletter field exists in the current frontend, but it should not silently collect personal data until Dede approves the subscription provider, consent wording, storage policy, and email workflow.

## Supabase migration boundary

The owner has directed that the existing Supabase database be used. Before implementation:

1. Read the current Supabase schema without writing to it.
2. Identify existing Myriad tables, schemas, extensions, and migration history.
3. Determine whether Dede tables can safely coexist or require a namespace.
4. Confirm whether any existing Myriad models should be reused rather than duplicated.
5. Prepare migrations and an impact report.
6. Get approval before applying any migration.

No credentials were requested or used in Phase 3.

## Phase 3 conclusion

The proposed schema supports the current Dede frontend, the Myriad architecture, staff-managed catalogue content, and reliable enquiry/email workflows. It intentionally avoids booking and payment complexity. The next step is Phase 4: read-only Supabase schema inspection and compatibility planning.
