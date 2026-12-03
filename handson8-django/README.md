# NetPulse Django - Hands-on 8

Independent Django 5.2 / SQLite learning workspace. It does not import the earlier
FastAPI/React application or read its database. Python 3.12+ is recommended.
The project-local `.venv` is already provisioned on this machine.
Open `NetPulse-Django.code-workspace` in a new VS Code window to work on this
project independently from the earlier capstone.

## Setup

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

macOS:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8085
```

Run `createsuperuser` interactively: choose your own username and password.
Passwords are never included in source or screenshots. Visit
<http://127.0.0.1:8085/admin/> and sign in to use Django's default add, view,
change, and delete screens. Admin search covers device ID, name, and IP;
sidebar filters cover device type and status.

This is a local development configuration, not a production deployment.
`DJANGO_SECRET_KEY` can be supplied through the environment. Without it a random
in-memory key is generated at startup; restarting the server invalidates sessions.
No secret or database is tracked.

## Project versus app

`netpulse_django/` is the project: settings and top-level URL configuration.
`devices/` is the app: the Device model, admin integration, and its own features.
`manage.py` is the command-line entry point.

## Model, ORM, and migrations

Device fields: unique `device_id`, name, Router/Switch/Server type, IP address,
Online/Offline status (default Online), location, and automatic creation time.
The independent database is `db.sqlite3` in this workspace only.

```sh
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test devices
```

Migrations describe schema changes in versioned Python files; `migrate` applies
them to SQLite. ORM queries use model fields instead of manually constructing SQL.
Tests create an isolated test database and never modify the learner database.

## Routes and MTV

- `/`: overview, with ORM-computed total/online/offline/distinct-location counts.
- `/devices/`: inventory, search, type/status filters, apply and clear actions.
- `/admin/`: Django Admin CRUD (login required).
- Add Device uses the reversed `admin:devices_device_add` URL.

Request flow: browser -> URL route -> view -> model/ORM -> SQLite -> template
-> browser. Templates inherit a shared base and use `block`, `for`, and `if`.
Inventory GET parameters are `q`, `device_type`, and `status`. All filters combine
with AND; search combines name/ID/IP/location using OR. Templates escape search
text, and the ORM parameterizes queries. GET requests do not change device data.

Before seeding, overview counts are correctly 0/0/0/0 and inventory is empty.

```sh
python manage.py check
python manage.py test
```

## Repeatable demo data

```sh
python manage.py seed_devices
python manage.py seed_devices
```

On a fresh database: first run creates 15; second creates 0 and finds 15 existing.
Each run prints created/existing/current-total counts. The predefined records are
5 Routers, 5 Switches, and 5 Servers across Chennai, Bengaluru, Hyderabad,
Coimbatore, and Mumbai: 11 Online and 4 Offline. The dashboard reads 15/11/4/5.

The command uses `get_or_create(device_id=..., defaults=...)` in a transaction.
Matching learner IDs are never overwritten, and unrelated learner records remain
untouched. Actual dashboard totals may therefore differ on a populated database.
There is deliberately no reset/delete operation.

## ORM shell exercise

```sh
python manage.py shell
```

```python
from devices.models import Device
Device.objects.all()                              # SELECT rows
Device.objects.count()                            # SELECT COUNT(*)
Device.objects.filter(status="Offline")           # WHERE status = ...
Device.objects.filter(device_type="Router")       # WHERE device_type = ...
Device.objects.filter(location="Chennai")         # WHERE location = ...
Device.objects.filter(device_name__icontains="core")  # WHERE name LIKE ...
print(Device.objects.filter(status="Offline").query) # inspect generated SQL
```

QuerySets are lazy: evaluation retrieves rows. `count()` performs a database
aggregate. Dashboard conditional counts use `Count` with `Q` filters; locations
use a distinct count. Inventory filters are read-only and use bound SQL parameters.

## Validation and PNG screenshot checklist

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
python manage.py test
```

- Empty overview and inventory, before seeding.
- Seeded overview: total 15 / online 11 / offline 4 / locations 5.
- Inventory, search, status and type filters, combined filters, clear action.
- Add Device follows the real reversed Admin URL (login required).
- Django Admin home, Devices changelist, add/change/delete controls.
- First and second seed output and passing test output.

Evidence belongs in `evidence/png/`; the single combined image is
`evidence/NetPulse_HandsOn08_All_Evidence.png`. Screenshots must show real running
pages and actual command output, not fabricated HTML summaries.

Authenticated Admin demonstration screenshots, if captured with an isolated test
database, are labeled as such. They do not imply a learner superuser exists.
Create your own superuser interactively for normal Admin use.

### Captured validation

- Django system checks: no issues.
- Migrations applied; drift check: no changes detected.
- All 18 isolated tests passed (actual output: `evidence/validation.txt`).
- First seed: created 15, existing 0, current total 15.
- Second seed: created 0, existing 15, current total 15.
- Read-only ORM shell results: `evidence/orm_queries.txt`.
- 21 real PNG screenshots plus one combined PNG; no HTML evidence files.
- Browser interaction checks verified search, all filter combinations, clear,
  Add Device navigation, and actual Admin add/change/delete in an isolated DB.

The main dashboard and inventory captures use this workspace's learner database
on port 8085. Empty-state and authenticated Admin captures use separate temporary
databases (8087 and 8086); the Admin header and combined-image captions identify
this. A permission-limited, unusable-password staff account was used only in the
temporary Admin database, not the learner database. No superuser or credentials
were created noninteractively.

Capture servers were temporary. Start `python manage.py runserver 127.0.0.1:8085`
to view the app again. Create your own Admin account with the interactive command
above. The learner database and its 15 seeded devices remain intact.
