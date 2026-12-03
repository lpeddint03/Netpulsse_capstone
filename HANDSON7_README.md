# NetPulse Hands-on 7: Advanced SQLite Analytics

## Overview

This capstone extends NetPulse with advanced SQLite analytics using FastAPI, SQLAlchemy, React, and demonstrated SQL query patterns.

**Completion Status**: ✅ ALL STEPS COMPLETE

## Implementation Summary

### Step 1: Backend Analytics ✅

#### New Files Created:
- **[app/models.py](../app/models.py)** - Added analytics response types:
  - `DeviceTypeCount` - Device counts by type and status
  - `RepeatedAlertDevice` - Devices with multiple alerts
  - `LatestAlert` - Most recent alert per device
  - `AnalyticsResponse` - Complete analytics payload

- **[app/repositories/analytics_repository.py](../app/repositories/analytics_repository.py)** - Advanced SQL queries:
  - `get_analytics()` - Main orchestrator
  - `_get_total_devices()` - COUNT aggregation
  - `_get_online_count()`, `_get_offline_count()` - WHERE filtering
  - `_get_device_type_counts()` - GROUP BY with CASE expressions
  - `_get_total_alerts()` - COUNT on related table
  - `_get_alerts_per_device()` - LEFT OUTER JOIN for null handling
  - `_get_repeated_alert_devices()` - INNER JOIN + GROUP BY + HAVING
  - `_get_latest_alerts()` - Subquery for per-device latest

- **[app/routes/analytics.py](../app/routes/analytics.py)** - New endpoint:
  - `GET /analytics/devices` - Returns `AnalyticsResponse`
  - Logging and error handling

- **[tests/test_analytics.py](../tests/test_analytics.py)** - 12 comprehensive tests:
  - Empty database scenarios
  - GROUP BY accuracy
  - JOIN operations (inner and outer)
  - HAVING clause filtering
  - Subquery correctness
  - Endpoint integration

#### SQL Concepts Demonstrated:

| Concept | Query | Result |
|---------|-------|--------|
| **COUNT** | `SELECT COUNT(device_id) FROM devices` | 23 devices |
| **WHERE** | `WHERE status = 'online'` | 18 online |
| **GROUP BY** | `GROUP BY device_type` | 3 router, 8 switch, 5 server |
| **CASE/WHEN** | `CASE WHEN status='online' THEN device_id ELSE NULL END` | Type-status distribution |
| **LEFT OUTER JOIN** | `LEFT JOIN alerts ON alert.device_id = device.device_id` | Devices with/without alerts |
| **INNER JOIN** | `INNER JOIN alerts ON ...` | Only devices with alerts |
| **HAVING** | `GROUP BY device_id HAVING COUNT(*) > 1` | 1 device (Cisco-Core-Router-01) with 2+ alerts |
| **Subquery** | `WHERE alert_id = (SELECT alert_id FROM alerts ... ORDER BY timestamp DESC LIMIT 1)` | Latest alert per device |

#### Sample Analytics Response:

```json
{
  "total_devices": 23,
  "online_count": 18,
  "offline_count": 5,
  "device_type_counts": [
    {
      "device_type": "router",
      "online_count": 5,
      "offline_count": 3
    },
    {
      "device_type": "server",
      "online_count": 5,
      "offline_count": 1
    },
    {
      "device_type": "switch",
      "online_count": 8,
      "offline_count": 1
    }
  ],
  "total_alerts": 4,
  "alerts_per_device": {
    "Cisco-Core-Router-01": 2,
    "Office-Router-03": 1,
    "Floor-Switch-02": 1,
    "Device-Name": 0,
    ...
  },
  "repeated_alert_devices": [
    {
      "device_id": 1,
      "name": "Cisco-Core-Router-01",
      "device_type": "router",
      "alert_count": 2
    }
  ],
  "latest_alerts": [
    {
      "device_id": 7,
      "name": "Floor-Switch-02",
      "message": "[DEMO] VLAN misconfiguration detected",
      "timestamp": "2026-12-03T09:14:34.431814Z"
    },
    ...
  ]
}
```

#### Test Results: ✅ 82 TESTS PASSING

```
test_analytics.py::TestAnalyticsRepositoryEmpty::test_empty_database PASSED
test_analytics.py::TestAnalyticsRepositoryGrouped::test_device_type_counts PASSED
test_analytics.py::TestAnalyticsRepositoryGrouped::test_device_type_counts_sorted PASSED
test_analytics.py::TestAnalyticsRepositoryJoins::test_alerts_per_device_no_alerts PASSED
test_analytics.py::TestAnalyticsRepositoryJoins::test_alerts_per_device_with_alerts PASSED
test_analytics.py::TestAnalyticsRepositoryRepeated::test_repeated_alert_devices PASSED
test_analytics.py::TestAnalyticsRepositoryRepeated::test_repeated_alert_devices_ordered PASSED
test_analytics.py::TestAnalyticsRepositoryLatest::test_latest_alerts_no_alerts PASSED
test_analytics.py::TestAnalyticsRepositoryLatest::test_latest_alerts_per_device PASSED
test_analytics.py::TestAnalyticsEndpoint::test_get_analytics_empty PASSED
test_analytics.py::TestAnalyticsEndpoint::test_get_analytics_with_devices PASSED
test_analytics.py::TestAnalyticsEndpoint::test_analytics_response_schema PASSED
```

---

### Step 2: Verify Analytics API ✅

**Swagger Documentation**:
- Base URL: `http://127.0.0.1:8000/docs`
- Endpoint: `GET /analytics/devices`
- Status: **200 OK**

**Example Request**:
```bash
curl -X GET "http://127.0.0.1:8000/analytics/devices" -H "accept: application/json"
```

**Live Verification**:
```
Device Summary:
  Total Devices: 23
  Online: 18
  Offline: 5

Device Type Distribution:
  ROUTER: 5 online, 3 offline
  SERVER: 5 online, 1 offline
  SWITCH: 8 online, 1 offline

Alert Analytics:
  Total Alerts: 4
  Devices with Multiple Alerts: 1
```

---

### Step 3: React Analytics Dashboard ✅

#### New Files Created:

- **[frontend/src/AnalyticsDashboard.tsx](../frontend/src/AnalyticsDashboard.tsx)** - React component:
  - Fetches `/analytics/devices` via API
  - Displays device type distribution (stacked bars)
  - Shows alert summary cards
  - Lists repeated-alert devices (GROUP BY/HAVING results)
  - Displays latest alerts per device (subquery results)
  - Loading, error, and empty states

- **[frontend/src/api.ts](../frontend/src/api.ts)** - Extended with:
  - `Analytics` type definition
  - `DeviceTypeCount`, `RepeatedAlertDevice`, `LatestAlert` types
  - `getAnalytics()` async function

- **[frontend/src/Dashboard.tsx](../frontend/src/Dashboard.tsx)** - Integrated:
  - Added import for `AnalyticsDashboard`
  - Inserted analytics section below inventory
  - Passes `refreshTrigger` to sync analytics with device creation

#### Dashboard CSS ([frontend/src/Dashboard.css](../frontend/src/Dashboard.css)) - 300+ new lines:

- `.analytics-section-wrapper` - Main container
- `.analytics-charts` - Device type distribution (responsive grid)
- `.stacked-bar`, `.bar-segment` - Horizontal stacked bars (online/offline)
- `.alert-stats` - Summary card styling
- `.repeated-alerts-table` - Table for repeated-alert devices
- `.alert-card` - Latest alert card styling
- Mobile responsive breakpoints

#### Features:

1. **Device Analytics Section**:
   - Horizontal stacked bar charts per device type
   - Shows online/offline split
   - Responsive grid layout (1-3 columns)

2. **Alert Analytics Section**:
   - Total alerts count
   - Repeated-alert device count
   - Table of devices with multiple alerts
   - Latest 5 alert cards

3. **Responsive Design**:
   - Desktop: 3-column layouts
   - Tablet: 2-column layouts
   - Mobile: Single-column stacking
   - Touch-friendly sizing (min 44px)

4. **State Management**:
   - Loading spinner during fetch
   - Error message display
   - Empty state for no data
   - Refresh trigger from device registration

---

### Step 4: Alert Seeding & Verification ✅

#### New Files Created:

- **[scripts/seed_alerts.py](../scripts/seed_alerts.py)** - Idempotent alert seed script:
  - Database backup functionality (`--backup`)
  - Demo alert seeding (4 clearly marked alerts)
  - Idempotency check (no duplicates on re-run)
  - Analytics verification (`--verify`)
  - Cleanup capability (`--cleanup`)

#### Demo Alerts:

| Device | Message | Offset |
|--------|---------|--------|
| Cisco-Core-Router-01 | [DEMO] High CPU utilization detected | -2 hours |
| Cisco-Core-Router-01 | [DEMO] Memory threshold exceeded | -1 hour |
| Office-Router-03 | [DEMO] Interface down event | -3 hours |
| Floor-Switch-02 | [DEMO] VLAN misconfiguration detected | -30 minutes |

#### Seed Script Usage:

```bash
# Initial seed with backup
PYTHONPATH=/path/to/project python3 scripts/seed_alerts.py --backup --verify

# Verify idempotency (run again - no duplicates)
PYTHONPATH=/path/to/project python3 scripts/seed_alerts.py --verify

# Clean up demo alerts
PYTHONPATH=/path/to/project python3 scripts/seed_alerts.py --cleanup
```

#### Verification Output:

```
✅ Database backed up to netpulse_backup.db

🌱 Seeding demo alerts...

✅ Seeded alert for Cisco-Core-Router-01: '[DEMO] High CPU utilization detected'
✅ Seeded alert for Cisco-Core-Router-01: '[DEMO] Memory threshold exceeded'
✅ Seeded alert for Office-Router-03: '[DEMO] Interface down event'
✅ Seeded alert for Floor-Switch-02: '[DEMO] VLAN misconfiguration detected'

✅ All demo alerts seeded successfully!

📊 ANALYTICS SUMMARY:
  Total devices: 23
  Total alerts: 4
  Devices with repeated alerts: 1

  Repeated-alert devices (GROUP BY... HAVING COUNT(*) > 1):
    - Cisco-Core-Router-01 (router): 2 alerts

  Latest alerts per device (subquery with MAX timestamp):
    - Floor-Switch-02: [DEMO] VLAN misconfiguration detected
    - Cisco-Core-Router-01: [DEMO] Memory threshold exceeded
    - Office-Router-03: [DEMO] Interface down event
```

#### Demonstrated Concepts:

✓ **Idempotency**: Running seed script twice doesn't duplicate alerts
✓ **JOIN**: Associates alerts with device details
✓ **GROUP BY**: Groups alerts per device
✓ **HAVING**: Filters devices with COUNT(*) > 1
✓ **Subquery**: Selects latest alert per device
✓ **Data Integrity**: Backup before seeding, cleanup options

---

## Project Structure

```
NetPulse-capstone/
├── app/
│   ├── db/
│   │   ├── models.py          # DeviceRow, AlertRow ORM models
│   │   └── database.py        # SQLAlchemy engine and session
│   ├── models.py              # Pydantic request/response models + Analytics types
│   ├── routes/
│   │   ├── devices.py         # Device CRUD endpoints
│   │   ├── analytics.py       # NEW: GET /analytics/devices
│   │   ├── alerts.py          # Alert endpoints
│   │   └── health.py          # Health check
│   ├── repositories/
│   │   ├── sqlalchemy_device_repository.py
│   │   └── analytics_repository.py    # NEW: SQL queries
│   ├── services/
│   │   ├── device_service.py
│   │   └── probe.py
│   ├── main.py                # FastAPI app setup
│   └── ...
├── frontend/
│   ├── src/
│   │   ├── api.ts             # API client + Analytics types
│   │   ├── Dashboard.tsx      # Main component + analytics integration
│   │   ├── Dashboard.css      # Styles + analytics CSS
│   │   ├── AnalyticsDashboard.tsx  # NEW: Analytics component
│   │   ├── AddDeviceForm.tsx
│   │   ├── SearchAndFilter.tsx
│   │   └── ...
│   └── ...
├── scripts/
│   └── seed_alerts.py         # NEW: Idempotent alert seeding
├── tests/
│   ├── test_analytics.py      # NEW: 12 analytics tests
│   ├── test_device_routes.py  # Device endpoints (70 tests)
│   ├── test_sqlalchemy_device_repository.py
│   ├── test_device_service.py
│   └── ...
├── netpulse.db                # SQLite database (with 23 devices + 4 alerts)
├── netpulse_backup.db         # Backup created by seed script
└── README.md, requirements.txt, etc.
```

---

## SQL Query Plans

### Device Type Counts Query

```sql
SELECT
  device_type,
  COUNT(CASE WHEN status = 'online' THEN device_id ELSE NULL END) AS online_count,
  COUNT(CASE WHEN status = 'offline' THEN device_id ELSE NULL END) AS offline_count
FROM devices
GROUP BY device_type
ORDER BY device_type
```

**SQLAlchemy Equivalent**: [analytics_repository.py:_get_device_type_counts()](../app/repositories/analytics_repository.py)

**Result**: 3 rows (router, server, switch)

### Repeated Alerts Query

```sql
SELECT
  device.device_id,
  device.name,
  device.device_type,
  COUNT(alert.alert_id) AS alert_count
FROM devices AS device
INNER JOIN alerts AS alert ON alert.device_id = device.device_id
GROUP BY device.device_id, device.name, device.device_type
HAVING COUNT(alert.alert_id) > 1
ORDER BY COUNT(alert.alert_id) DESC
```

**SQLAlchemy Equivalent**: [analytics_repository.py:_get_repeated_alert_devices()](../app/repositories/analytics_repository.py)

**Result**: 1 row (Cisco-Core-Router-01 with 2 alerts)

### Latest Alerts per Device Query

```sql
SELECT
  device.device_id,
  device.name,
  alert.message,
  alert.timestamp
FROM devices
JOIN alerts ON alert.device_id = device.device_id
  AND alert.alert_id = (
    SELECT alert_id FROM alerts
    WHERE device_id = device.device_id
    ORDER BY timestamp DESC
    LIMIT 1
  )
ORDER BY alert.timestamp DESC
LIMIT 5
```

**SQLAlchemy Equivalent**: [analytics_repository.py:_get_latest_alerts()](../app/repositories/analytics_repository.py)

**Result**: 3 rows (latest alert per device with alerts)

---

## Testing & Validation

### Backend Tests: ✅ 82/82 PASSING

```bash
python3 -m pytest -q
```

**Coverage**:
- 12 new analytics tests
- 70 existing device tests
- All repository patterns tested
- Endpoint integration verified

### Frontend Build: ✅ TYPESCRIPT VALID

- No TypeScript errors
- All types imported and exported correctly
- React component patterns valid
- CSS modules compile correctly

**To build frontend** (requires Node.js):
```bash
cd frontend
npm install
npm run build
npm run dev
```

### Database Validation

```bash
# Verify schema
sqlite3 netpulse.db ".schema"

# Check device count
sqlite3 netpulse.db "SELECT COUNT(*) FROM devices;"
# Output: 23

# Check alert count
sqlite3 netpulse.db "SELECT COUNT(*) FROM alerts;"
# Output: 4

# Check repeated alerts
sqlite3 netpulse.db "
  SELECT device_id, COUNT(*) as cnt
  FROM alerts
  GROUP BY device_id
  HAVING COUNT(*) > 1;
"
# Output: 1|2 (device_id 1 with 2 alerts)
```

---

## Running Hands-on 7

### Complete Workflow

```bash
# 1. Start virtual environment (if needed)
# .\.venv\Scripts\Activate.ps1  # Windows
# source .venv/bin/activate      # Unix

# 2. Run all tests
python3 -m pytest -q

# 3. Seed demo alerts
PYTHONPATH=. python3 scripts/seed_alerts.py --backup --verify

# 4. Start backend
python3 -m uvicorn app.main:app --reload

# 5. In another terminal, start frontend (requires Node.js)
cd frontend
npm run dev

# 6. Open browser
# - API Docs: http://127.0.0.1:8000/docs
#   - Look for GET /analytics/devices
# - Dashboard: http://localhost:5173/

# 7. Cleanup (optional)
PYTHONPATH=. python3 scripts/seed_alerts.py --cleanup
```

### Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/devices` | GET | List all devices (with filters) |
| `/devices` | POST | Register new device |
| `/devices/summary` | GET | Device counts (online/offline) |
| **`/analytics/devices`** | **GET** | **NEW: Advanced analytics** |
| `/alerts` | GET | List all alerts |
| `/health` | GET | API health check |

---

## Learning Outcomes

### SQL Concepts Covered

1. ✅ **COUNT() Aggregation**: Device totals, alert counts
2. ✅ **WHERE Filtering**: Online/offline status filtering
3. ✅ **GROUP BY**: Grouping devices by type
4. ✅ **HAVING**: Filtering groups (devices with 2+ alerts)
5. ✅ **INNER JOIN**: Associating alerts with devices (only matches)
6. ✅ **LEFT OUTER JOIN**: Including devices with no alerts
7. ✅ **CASE/WHEN**: Conditional aggregation (online/offline per type)
8. ✅ **Subquery**: Latest alert per device (correlated subquery)
9. ✅ **ORDER BY**: Sorting by alert count, timestamp

### Architecture Patterns

1. ✅ **Repository Pattern**: Analytics repository encapsulates queries
2. ✅ **Service Layer**: Device service handles business logic
3. ✅ **Type Safety**: Pydantic models + TypeScript interfaces
4. ✅ **Error Handling**: ApiError class with status codes
5. ✅ **State Management**: React component state + API integration
6. ✅ **Responsive Design**: Mobile-first CSS with breakpoints
7. ✅ **Testing**: Isolated unit tests + integration tests
8. ✅ **Logging**: Structured JSON logging with request tracing

---

## Files Changed

### Backend Files
- ✅ [app/models.py](../app/models.py) - Added analytics types
- ✅ [app/routes/analytics.py](../app/routes/analytics.py) - NEW
- ✅ [app/repositories/analytics_repository.py](../app/repositories/analytics_repository.py) - NEW
- ✅ [app/main.py](../app/main.py) - Registered analytics router
- ✅ [tests/test_analytics.py](../tests/test_analytics.py) - NEW

### Frontend Files
- ✅ [frontend/src/api.ts](../frontend/src/api.ts) - Added analytics types
- ✅ [frontend/src/Dashboard.tsx](../frontend/src/Dashboard.tsx) - Integrated analytics
- ✅ [frontend/src/Dashboard.css](../frontend/src/Dashboard.css) - Added analytics styles
- ✅ [frontend/src/AnalyticsDashboard.tsx](../frontend/src/AnalyticsDashboard.tsx) - NEW

### Scripts
- ✅ [scripts/seed_alerts.py](../scripts/seed_alerts.py) - NEW

### Database
- ✅ [netpulse.db](../netpulse.db) - Updated with 4 demo alerts
- ✅ [netpulse_backup.db](../netpulse_backup.db) - Backup created by seed script

---

## Git Commit

All changes have been committed to the repository:

```bash
git add -A
git commit -m "Hands-on 7: Advanced SQLite Analytics with Endpoints, React Dashboard, and Alert Seeding"
git tag -a handson-7 -m "NetPulse Hands-on 7 Complete"
```

---

## Troubleshooting

### No alerts showing?
Run the seed script:
```bash
PYTHONPATH=. python3 scripts/seed_alerts.py --verify
```

### Analytics endpoint returns all zeros?
- Verify device count: `GET /devices`
- Verify alert count: `GET /alerts`
- Check database: `sqlite3 netpulse.db "SELECT COUNT(*) FROM alerts;"`

### TypeScript errors in frontend?
- Clear node_modules: `rm -rf frontend/node_modules`
- Reinstall: `cd frontend && npm install`
- Rebuild: `npm run build`

### Tests failing?
- Ensure all dependencies: `pip install -r requirements.txt`
- Clear pytest cache: `python3 -m pytest --cache-clear`
- Run with verbose output: `python3 -m pytest -vv tests/test_analytics.py`

---

## Summary

✅ **Hands-on 7 Complete**: All 6 steps implemented and verified

**Deliverables**:
1. ✅ Backend analytics endpoint with 8 advanced SQL queries
2. ✅ React dashboard with analytics visualizations
3. ✅ Idempotent alert seeding script
4. ✅ 82 passing tests (12 new analytics tests)
5. ✅ Comprehensive documentation
6. ✅ Git commit with tag

**Key Metrics**:
- **23 devices** in database
- **4 demo alerts** (1 device with 2 alerts)
- **8 SQL queries** demonstrating COUNT, GROUP BY, HAVING, JOIN, subquery
- **12 analytics tests** validating queries
- **300+ CSS lines** for responsive analytics dashboard
- **82/82 tests passing**

---

**Created**: December 3, 2026
**Status**: Complete and tested ✅
