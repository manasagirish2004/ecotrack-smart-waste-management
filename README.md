# EcoTrack — Smart Waste Management System

A full-stack Django implementation of a Smart Waste Management System: smart-bin
tracking, on-demand pickup requests, collection-route optimisation, complaints,
a recycling directory, a resident rewards program, a REST API, and a rule-based
recommendation/intelligence layer — no external AI service, paid API, or
extra infrastructure (Postgres/MySQL/Docker/Redis/Celery/Node) required.

## Feature overview

- **Accounts & roles** — Resident, Collector/Driver and City Administrator roles,
  each with a tailored dashboard. Auth via Django's built-in system (register,
  login, logout, password change, editable profile with photo upload).
- **Smart bins** — fill-level %, category, location, status, sensor reading
  history, search/filter/pagination.
- **Recycling directory** — drop-off centers with accepted waste categories.
- **Pickup requests** — residents request on-demand collection; priority is
  auto-assigned by the rule-based engine.
- **Collection routes** — vehicles, drivers, ordered stops; a **greedy
  nearest-neighbour heuristic** (haversine distance + urgency weighting) can
  re-order a route's stops with one click — entirely self-contained Python,
  no mapping API key needed.
- **Complaints** — missed pickups, illegal dumping, overflowing/damaged bins;
  reporting awards reward points.
- **Rewards** — points ledger, a redeemable item catalog, and redemption history.
- **Notifications** — in-app, with an AJAX "mark as read".
- **REST API** — full DRF layer under `/api/` (browsable API, session auth,
  pagination, search/ordering, role-aware permissions).
- **Customised Django admin** — fill-level colour bars, bulk actions
  (mark collected / resolved / completed), inlines, autocomplete fields.
- **SEO basics** — meta description tags, `robots.txt`, `sitemap.xml`.
- **Custom error pages** — 404 and 500.
- **Sample data** — `python manage.py seed_data` populates realistic demo data.
- **Automated tests** — a `tests.py` per app covering models and key views.

## Project layout

```
myproject/
├── manage.py
├── requirements.txt
├── db.sqlite3              (created after migrate)
├── myproject/               # settings, root urls, wsgi/asgi
├── accounts/                 # Profile model, auth views
├── waste/                    # WasteCategory, SmartBin, BinFillReading, RecyclingCenter
├── operations/               # Vehicle, CollectionRoute, RouteStop, PickupRequest, Complaint
├── engagement/                # RewardTransaction, RewardItem, Redemption, Notification
├── core/                     # home/dashboard views, rule-based intelligence engine, seed_data command
├── api/                      # DRF serializers/viewsets/urls
├── templates/                # all HTML templates (base + per-app)
├── static/                   # css/js
└── media/                    # user uploads (profile photos, pickup/complaint photos)
```

## Setup

From **outside** this folder:

```bash
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
```

Then, inside the `myproject` folder:

```bash
cd myproject
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_data          # optional but recommended — realistic demo data
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**.

### Demo accounts created by `seed_data`

| Role      | Username     | Password       |
|-----------|--------------|----------------|
| Admin     | `admin`      | `admin123`     |
| Resident  | `resident1`…`resident8` | `resident123` |
| Collector | `collector1`…`collector4` | `collector123` |

(These are in addition to whatever superuser you create yourself with
`createsuperuser`.)

## Running tests

```bash
python manage.py test
```

## REST API

Browsable API root: `http://127.0.0.1:8000/api/`. Key endpoints:

- `GET /api/categories/`, `GET /api/bins/`, `GET /api/bins/needing_attention/`
- `GET/POST /api/pickup-requests/`, `GET/POST /api/complaints/`
- `GET /api/routes/` (collector sees own routes, admin sees all)
- `GET /api/notifications/`, `POST /api/notifications/{id}/mark_read/`
- `GET /api/reward-items/`, `GET /api/reward-transactions/`

Session authentication is used, so log in via the normal web UI (or
`/api/auth/login/`) before calling authenticated endpoints, or use
`rest_framework.authentication.BasicAuthentication` with `curl -u user:pass`.

## Notes on the intelligence layer

`core/intelligence.py` contains all of the "smart" logic, and it is 100%
deterministic, explainable Python — no external AI/ML API key required:

- `bin_priority_score` / `bins_needing_attention` — urgency scoring from fill
  level, hazard flag, and days since last collection.
- `compute_pickup_priority` — assigns Low/Medium/High priority to pickup
  requests based on category hazard flag and requested date proximity.
- `optimize_stop_order` — greedy nearest-neighbour route ordering using the
  haversine formula, weighted by bin urgency.
- `segregation_tip` — returns category-specific disposal guidance.
- `build_admin_insights` — aggregates urgent bins, pending requests, open
  complaints and a simple complaint "hotspot" for the admin dashboard.

## Design notes / trade-offs

- SQLite3 only, `DEBUG = True`, and a placeholder `SECRET_KEY` — this is a
  learning/demo-quality configuration. Rotate the secret key, set `DEBUG =
  False`, and configure `ALLOWED_HOSTS` before any real deployment.
- Media uploads (profile photos, pickup/complaint photos) are stored locally
  under `media/` and served by Django's dev server only while `DEBUG=True`.
- Migrations are checked into the repo as usual Django practice — if you
  change any model, run `python manage.py makemigrations` before `migrate`.
