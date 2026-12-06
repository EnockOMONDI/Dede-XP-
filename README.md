# Dede Expeditions website

This is the isolated migration workspace for converting the Dede Expeditions static frontend into a Django application following the audited Myriad architecture.

Current status: Phase 3 domain-model design complete. The standard Django project scaffold exists; no Dede apps, models, migrations, database connection, or email integration have been started.

## Local setup

```bash
source .venv/bin/activate
env -u PYTHONPATH .venv/bin/python -m pip install -r requirements/base.txt
```

This workspace currently inherits a machine-level `PYTHONPATH`; unset it when running project commands so the virtual environment remains isolated.

Copy `.env.example` to `.env` for local settings. Real secrets must remain outside Git.

## Project documents

- `PROJECT_PLAN.md` — approved implementation plan
- `PHASE_1_AUDIT.md` — current frontend inventory and conversion findings
- `PHASE_2_ARCHITECTURE.md` — confirmed Myriad architecture and Dede mapping
- `PHASE_3_DOMAIN_MODEL.md` — proposed Dede entities and relationships

The original static frontend remains preserved in the sibling folder `dede expedition website 2026`.
