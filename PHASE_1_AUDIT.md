# Phase 1 — Dede frontend audit

## Scope

This audit covers the isolated copy of the existing static frontend. No source changes were made to the original frontend during this phase.

## Repository and runtime

- Project: `dede website 2026`
- Original reference: sibling folder `dede expedition website 2026`
- Git branch: `feature/dede-django-migration`
- Current implementation: static HTML, CSS, and JavaScript
- Local command used by the original project: `python3 -m http.server 8765`
- Current page entry point: `index.html`
- Standard Django project scaffold now exists in `config/` with `manage.py`.
- No Django apps, migrations, database connection, or backend routes exist yet

## Current file structure

```text
index.html
styles.css
script.js
assets/
  local fonts
  local logo assets
  local hero and section photography
README.md
```

The new workspace also contains the setup files created for this migration: `.gitignore`, `.env.example`, `requirements/base.txt`, `PROJECT_PLAN.md`, and this audit.

The Django scaffold is intentionally limited to the standard project files. Myriad-style apps and settings will be designed and created only in Phase 2 after review.

## Frontend composition

`index.html` is a single long homepage containing:

1. Merged top contact bar and primary navigation
2. Hero slider
3. Who We Serve
4. What We Do
5. MICE and Business Travel carousel
6. Explore Kenya carousel
7. Signature Journeys
8. Why Dede Expeditions
9. Track record statistics
10. Travel trade partner section
11. Credentials
12. Testimonials
13. Planning call-to-action
14. Footer, newsletter field, contact details, enquiry tab, and WhatsApp button

## JavaScript responsibilities

`script.js` currently owns both content and interaction logic:

- Navigation menu data and desktop dropdown generation
- Mobile accordion menu generation
- Header scroll behavior
- Nairobi time display
- Three-slide hero slider and controls
- Who We Serve card data
- What We Do card data
- MICE carousel data and controls
- Kenya carousel data and controls
- Signature journey data
- Why Dede content
- Credential cards
- Testimonials
- Footer service and quick-link lists
- External image CDN URLs and internal link targets

This is the main conversion boundary: the content arrays should eventually move into Django models or view context, while the interaction code can remain client-side where appropriate.

## Navigation inventory

Primary navigation currently includes:

- Tours and Safaris
- International Trips
- MICE & Corporate Travel
- Student Travel
- Travel Support
- About
- Services

The top contact strip includes phone, email, careers, blog, social links, and other reference links. The JavaScript currently removes some topbar items and moves social links as part of the merged-header behavior.

## Responsive behavior

Breakpoints currently exist at approximately 1250px, 1023px, 700px, and 1024px-plus.

Desktop behavior includes:

- Merged fixed header shell
- Desktop navigation dropdowns
- Large hero layout
- Multi-column content grids

Mobile behavior includes:

- Hidden desktop navigation
- Mobile menu toggle
- Expandable submenu groups
- Single-column cards and carousels
- Mobile footer stacking
- Hidden vertical enquiry tab

The mobile menu is functional but should be regression-tested during template conversion so text remains inside the menu boundary and submenu items remain contained on small screens.

## Assets

Local assets include Dede logos, hero images, section images, fonts, and credential imagery. Some lower-page photography and credential imagery in `script.js` still references the Sanity CDN. These external dependencies must be reviewed before production conversion.

## Backend conversion map

| Current frontend concern | Future Django location |
| --- | --- |
| Homepage structure | `templates/website/home.html` |
| Shared shell | `templates/website/base.html` |
| Header/navigation | `templates/website/partials/navbar.html` |
| Footer | `templates/website/partials/footer.html` |
| Hero slides | `travel` content model or approved site settings model |
| Services and experiences | `travel` app |
| Destinations and packages | `travel` app |
| Contact/enquiry workflows | `inquiries` app |
| Email jobs | `notifications` app |
| CSS, JavaScript, local images and fonts | `static/website/` |
| Staff content editing | Django admin |

## Findings requiring confirmation before Phase 2

1. Whether Dede should share the existing Myriad Supabase database or use a separate Supabase project/database.
2. Which current Dede content is approved for publication versus placeholder/reference content.
3. Whether all externally hosted CDN images should be downloaded, retained remotely, or replaced with approved Dede assets.
4. Which Dede services require enquiry forms and which require full package or booking workflows.
5. The approved email provider, sender address, team recipient, and domain authentication status.
6. The final production host, allowed hosts, CSRF origins, and deployment target.

## Phase 1 conclusion

The frontend is suitable for a staged Django conversion. The most important work is separating content from presentation and preserving the current responsive behavior while introducing the Myriad-style `travel`, `inquiries`, `notifications`, and `website` app boundaries.
