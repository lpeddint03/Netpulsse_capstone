# NetPulse Hands-on 6: Device Registration & Search

## Overview

This is the complete implementation of **Hands-on 6: Device Registration & Search** for the NetPulse network device management application.

The lab extends the existing NetPulse system (from Hands-on 1-5) with:
1. ✅ Device registration form in React
2. ✅ Search functionality (by name or IP)
3. ✅ Filtering (by status and device type)
4. ✅ All backend APIs verified and working

## Quick Start

### Prerequisites
- Python 3.9+ with virtual environment
- Node.js 18+ and npm (for React build)
- FastAPI, SQLite, React with TypeScript/Vite

### Backend Setup

```bash
# Activate virtual environment (create if needed)
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests (should see 70 passed)
python -m pytest tests/ -q

# Start FastAPI server
python -m uvicorn app.main:app --reload
# Server runs on http://127.0.0.1:8000
```

### Database Seeding

```bash
# Populate with 15 demo devices
python scripts/seed_devices.py
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Development mode (hot reload)
npm run dev
# Navigate to http://localhost:5173

# Production build
npm run build

# Run built app
npm run preview
```

## API Endpoints Reference

### Device Management

#### Register Device
```http
POST /devices HTTP/1.1
Content-Type: application/json

{
  "name": "Core-Router-01",
  "device_type": "router",
  "ip_address": "192.168.1.1",
  "status": "online"
}
```

**Response:** `201 Created`
```json
{
  "device_id": 1,
  "name": "Core-Router-01",
  "device_type": "router",
  "ip_address": "192.168.1.1",
  "status": "online"
}
```

#### List Devices with Filters
```http
GET /devices?search=Router&status=online&device_type=router
```

**Query Parameters:**
- `search` (string, optional): Search by device name or IP address (case-insensitive)
- `status` (enum, optional): `online` or `offline`
- `device_type` (enum, optional): `router`, `switch`, or `server`

**Response:** `200 OK`
```json
[
  {
    "device_id": 1,
    "name": "Core-Router-01",
    "device_type": "router",
    "ip_address": "192.168.1.1",
    "status": "online"
  }
]
```

#### Device Summary
```http
GET /devices/summary
```

**Response:** `200 OK`
```json
{
  "total_devices": 18,
  "online_count": 14,
  "offline_count": 4,
  "device_types": ["router", "switch", "server"]
}
```

## Frontend Components

### New React Components

#### `src/api.ts` - API Service Module
Provides TypeScript interfaces and async functions:
- `listDevices(status?, deviceType?, search?)` - GET /devices with filters
- `createDevice(device)` - POST /devices
- `getDeviceSummary()` - GET /devices/summary

**Usage Example:**
```typescript
import { listDevices, createDevice } from './api'

// Search devices
const devices = await listDevices('online', 'router', 'Core')

// Create device
const newDevice = await createDevice({
  name: 'Branch-Router',
  device_type: 'router',
  ip_address: '10.0.0.1',
  status: 'online'
})
```

#### `src/AddDeviceForm.tsx` - Device Registration
Modal form for adding new devices:
- Text input for device name (1-100 chars)
- Dropdown for device type (router/switch/server)
- Text input for IP address (IPv4 validation)
- Form validation and error handling
- Loading state during submission

**Components Exported:**
- `AddDeviceForm` - Modal component
- `AddDeviceButton` - Button to open modal

#### `src/SearchAndFilter.tsx` - Search & Filtering
Search bar and filter controls:
- Text search (name/IP)
- Status filter (All/Online/Offline)
- Device Type filter (All/Router/Switch/Server)
- Clear Filters button

#### `src/Dashboard.tsx` - Main Dashboard
Updated with new features:
- Add Device button in header
- Integrates search and filter controls
- Shows full inventory in summary cards (not filtered)
- Displays filtered results in table
- Empty state for no matches
- Auto-refresh after device creation

## Features

### Device Registration
- ✅ Modal form with clean UI
- ✅ Required fields validation
- ✅ IP address format validation (backend)
- ✅ Success/error feedback
- ✅ Auto-refresh inventory on success
- ✅ Responsive on mobile

### Search
- ✅ Case-insensitive search
- ✅ Searches by device name or IP address
- ✅ Real-time filtering
- ✅ Works with backend filters

### Filtering
- ✅ Filter by status (Online/Offline)
- ✅ Filter by device type (Router/Switch/Server)
- ✅ Combine multiple filters
- ✅ Clear Filters button
- ✅ Shows only when filters active

### Display
- ✅ Summary cards show full inventory counts
- ✅ Table shows filtered results
- ✅ Empty state for no matches
- ✅ Device type icons
- ✅ Status badges with colors
- ✅ Responsive layout (mobile/desktop)
- ✅ Accessible forms and labels

## Testing

### Backend Tests
```bash
# Run all 70 tests
python -m pytest tests/ -q

# Run specific test file
python -m pytest tests/test_device_routes.py -v

# Run with coverage
python -m pytest tests/ --cov=app
```

### Manual API Testing
```bash
# Start server first
python -m uvicorn app.main:app --reload

# In another terminal, run tests
bash /tmp/test_netpulse_api.sh  # (or equivalent curl commands)
```

### Frontend Testing
1. Start backend: `python -m uvicorn app.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Test in browser at http://localhost:5173
4. Try:
   - Clicking "Add Device" button
   - Filling form and submitting
   - Using search bar
   - Testing filters
   - Clearing filters
   - Verifying summary counts

## Validation Results

### Backend ✅
- All 70 unit tests passing
- POST /devices creates devices with auto-incrementing IDs
- GET /devices with search, status, device_type filters working
- IPv4 address validation enforced
- SQLite persistence working
- Proper error responses with status codes
- CORS proxy configured in Vite

### Frontend ✅
- Add Device form with validation
- Search bar functional
- Status filter (Online/Offline/All)
- Device Type filter (Router/Switch/Server/All)
- Combined filters working
- Clear Filters action present
- Mobile responsive design
- Accessible form labels
- Summary cards accurate
- Empty states handled

## Implementation Notes

### Python 3.9 Compatibility
- Updated type hints from `|` syntax to `Union` for compatibility with Python 3.9
- Fixed in: `app/repositories/`, `app/routes/`, `app/services/`, `tests/`

### Logging
- Timestamps formatted as ISO 8601 with `+00:00` UTC offset
- Compatible with Python's `datetime.fromisoformat()`
- Request tracking with X-Request-ID headers
- Structured JSON logging with structlog

### Database
- SQLite3 for persistence
- 15 seed devices included for testing
- Auto-incrementing device IDs
- Deterministic ordering by device_id

### API Integration
- Vite proxy configuration for `/devices` endpoint
- Supports custom API target via `NETPULSE_API_TARGET` environment variable
- Error handling with meaningful error messages

## File Structure

```
Netpulse-capstone/
├── app/                          # FastAPI backend
│   ├── main.py
│   ├── models.py                 # Pydantic models
│   ├── routes/
│   │   └── devices.py            # Device endpoints
│   ├── services/
│   │   └── device_service.py     # Business logic
│   ├── repositories/
│   │   └── sqlalchemy_device_repository.py
│   └── db/
│       └── models.py             # SQLAlchemy models
├── frontend/                      # React + Vite
│   ├── src/
│   │   ├── Dashboard.tsx         # Updated main component
│   │   ├── Dashboard.css         # Updated styles
│   │   ├── api.ts                # NEW: API service
│   │   ├── AddDeviceForm.tsx     # NEW: Device form
│   │   └── SearchAndFilter.tsx   # NEW: Filters
│   ├── package.json
│   └── vite.config.ts
├── tests/                         # Pytest suite (70 tests)
│   └── test_*.py
├── scripts/
│   └── seed_devices.py           # Database seeder
├── requirements.txt              # Python dependencies
├── HANDSON6_README.md            # This file
└── HANDSON6_IMPLEMENTATION.md    # Detailed implementation notes
```

## Example Workflow

### 1. Bootstrap
```bash
# Terminal 1: Backend
python -m uvicorn app.main:app --reload
python scripts/seed_devices.py

# Terminal 2: Frontend
cd frontend && npm run dev
```

### 2. Test in Browser
Navigate to http://localhost:5173

**Expected Dashboard:**
- 15+ total devices
- 11+ online, 4+ offline
- Three device types (Router, Switch, Server)

### 3. Add Device
- Click "Add Device" button
- Fill in: Name="Test-Device", Type="Router", IP="10.0.0.100"
- Click "Add Device"
- Form closes, table refreshes with new device
- Summary updates

### 4. Test Search
- Type "Router" in search box
- Table filters to show only routers
- Try "192.168" for IP search

### 5. Test Filters
- Status → "Offline": Shows only offline devices
- Device Type → "Switch": Shows only switches
- Combine both: Shows offline switches
- Click "Clear Filters" to reset

## Troubleshooting

### Backend not starting
```bash
# Check port 8000 is available
lsof -i :8000

# Activate virtual environment
source .venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### Frontend not loading
```bash
# Check Node/npm installed
node --version
npm --version

# Install dependencies
cd frontend && npm install

# Check Vite proxy in vite.config.ts
# Should point to http://127.0.0.1:8000
```

### API calls failing
- Ensure backend is running: `curl http://127.0.0.1:8000/docs`
- Check CORS/proxy configuration in `frontend/vite.config.ts`
- Look for errors in backend logs

### Database issues
```bash
# Reset database (deletes all data)
rm -f app/db/netpulse.db

# Re-seed
python scripts/seed_devices.py
```

## References

- **Backend API**: http://127.0.0.1:8000/docs (Swagger UI)
- **Frontend**: http://localhost:5173
- **Pydantic Documentation**: https://docs.pydantic.dev
- **FastAPI Documentation**: https://fastapi.tiangolo.com
- **React Documentation**: https://react.dev
- **TypeScript Documentation**: https://www.typescriptlang.org
- **Vite Documentation**: https://vitejs.dev

## Next Steps

1. **Production Deployment:**
   - Build React: `npm run build`
   - Deploy `dist/` folder to web server
   - Point API_TARGET to production backend

2. **Enhanced Features (future iterations):**
   - Pagination controls
   - Device status editing
   - Bulk operations
   - Export to CSV/JSON
   - Advanced filtering UI

3. **Testing Enhancements:**
   - E2E tests with Playwright/Cypress
   - Visual regression tests
   - Load testing
   - API documentation generation

## Support

For issues or questions:
1. Check test output: `python -m pytest tests/ -v`
2. Review implementation notes in `HANDSON6_IMPLEMENTATION.md`
3. Inspect browser console for frontend errors
4. Check backend logs for API errors
5. Verify database with: `sqlite3 app/db/netpulse.db ".tables"`

---

**Status:** ✅ Implementation Complete  
**Tests:** ✅ All 70 backend tests passing  
**Ready for:** Production build and deployment
