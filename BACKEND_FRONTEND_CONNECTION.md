# Backend + Frontend Connection Guide

## Current Status ✅

| Component | Port | Status | URL |
|-----------|------|--------|-----|
| **Frontend** (Vite Dev Server) | 5173 | ✅ Running | http://localhost:5173 |
| **Backend** (FastAPI + Uvicorn) | 8000 | ✅ Running | http://localhost:8000 |

---

## How They Connect

### Architecture Diagram:
```
┌─────────────────────────────────────────────────────────────┐
│ User's Browser (http://localhost:5173)                      │
│ ┌───────────────────────────────────────────────────────┐   │
│ │ React Frontend (Vite Dev Server)                      │   │
│ │ • Makes API requests to: /api/v1/*                    │   │
│ └───────────────────┬───────────────────────────────────┘   │
└─────────────────────┼───────────────────────────────────────┘
                      │ Request: /api/v1/shipments
                      │ (Intercepted by Vite proxy)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ Vite Dev Server Proxy (localhost:5173)                      │
│ Routes /api/* → http://localhost:8000                       │
│ Request becomes: http://localhost:8000/api/v1/shipments     │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ Backend API (FastAPI on http://localhost:8000)              │
│ ┌───────────────────────────────────────────────────────┐   │
│ │ POST   /api/v1/login/token      → User Authentication │   │
│ │ GET    /api/v1/shipments        → List Shipments       │   │
│ │ POST   /api/v1/shipments        → Create Shipment      │   │
│ │ GET    /api/v1/analytics        → Analytics Data       │   │
│ │ WebSocket /ws                   → Real-time Updates    │   │
│ └───────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Configuration Files

### 1. Frontend Configuration
**File:** `frontend/.env`
```dotenv
VITE_GOOGLE_MAPS_API_KEY=AIzaSyBV3epF9qx2JphGtcg52VppppYFFGHYT0c
VITE_API_BASE_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

**File:** `frontend/vite.config.js`
```javascript
server: {
    port: 5173,
    proxy: {
        '/api': {
            target: 'http://127.0.0.1:8000',
            changeOrigin: true
        },
        '/ws': {
            target: 'ws://127.0.0.1:8000',
            ws: true
        }
    }
}
```

### 2. Backend Configuration (Supabase)
**File:** `backend/.env`
```dotenv
# SOURCE_DATABASE_URL: local SQLITE database file holding your existing data.
# (This is the source used for migration to Supabase.)
SOURCE_DATABASE_URL="sqlite:///shipping_v3.db"

# TARGET_DATABASE_URL: Your Supabase Postgres database.
# Replace <YOUR_SUPABASE_DB_PASSWORD> with the real password.
TARGET_DATABASE_URL="postgresql://postgres:<YOUR_SUPABASE_DB_PASSWORD>@rjbvhduluxdxmfmucxpj.supabase.co:5432/postgres"

# Keep DATABASE_URL set so the backend uses Supabase by default.
DATABASE_URL="postgresql://postgres:<YOUR_SUPABASE_DB_PASSWORD>@rjbvhduluxdxmfmucxpj.supabase.co:5432/postgres"

PROJECT_NAME="Real-Time Unified Shipment Tracking Platform"
VERSION="1.0.0"
REDIS_URL="redis://localhost:6379/0"
SECRET_KEY="your-super-secret-key"
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Optional Supabase configuration for auth/storage integration
SUPABASE_URL="https://rjbvhduluxdxmfmucxpj.supabase.co"
SUPABASE_SERVICE_ROLE_KEY="<YOUR_SUPABASE_SERVICE_ROLE_KEY>"
SUPABASE_ANON_KEY="<YOUR_SUPABASE_ANON_KEY>"
```

#### Migrate Local Sqlite Data into Supabase
Run the provided migration script after configuring the `.env` values:

```powershell
cd backend
python -m backend.scripts.migrate_to_supabase
```

> ✅ Make sure `SOURCE_DATABASE_URL` points to your local sqlite file and `TARGET_DATABASE_URL` points to your Supabase Postgres instance.

**File:** `backend/app/main.py`
```python
# CORS enabled for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## API Client Setup

### Frontend API Service
**File:** `frontend/src/services/api.js`
```javascript
import axios from 'axios';

const api = axios.create({
    baseURL: '/api/v1',  // Relative URL (proxied to backend)
});

// Auto-attach JWT token to requests
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export default api;
```

### Usage in React Components:
```javascript
import api from '@/services/api';

// Get shipments
const response = await api.get('/shipments');

// Create shipment
const response = await api.post('/shipments', {
    origin: '...',
    destination: '...'
});

// Login
const response = await api.post('/login/token', {
    username: 'user@example.com',
    password: 'password'
});
```

---

## Available Endpoints

### Authentication
- `POST /api/v1/login/token` - User login
- `GET /api/v1/login/me` - Get current user

### Shipments
- `GET /api/v1/shipments` - List all shipments
- `POST /api/v1/shipments` - Create new shipment
- `GET /api/v1/shipments/{id}` - Get shipment details
- `PATCH /api/v1/shipments/{id}` - Update shipment

### Analytics
- `GET /api/v1/analytics` - Get analytics data
- `GET /api/v1/analytics/summary` - Get summary stats

### Notifications
- `GET /api/v1/notifications` - Get user notifications
- `PUT /api/v1/notifications/{id}` - Mark as read

### WebSocket (Real-time)
- `WebSocket /ws` - Real-time shipment updates

---

## Testing the Connection

### Method 1: Browser DevTools
1. Open http://localhost:5173 in browser
2. Press `F12` to open DevTools
3. Go to **Network** tab
4. Create a shipment to see API calls
5. All `/api/v1/` requests should show as successful (200/201)

### Method 2: API Documentation
1. Visit http://localhost:8000/docs
2. Try endpoints directly from Swagger UI
3. All endpoints should work

### Method 3: PowerShell Test
```powershell
# Test health check
Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing

# Test API
Invoke-WebRequest -Uri "http://localhost:8000/api/v1/shipments" -UseBasicParsing
```

---

## How to Start Both Services

### Method 1: Manual (In Separate Terminals)

**Terminal 1 - Backend:**
```powershell
cd "d:\SD card\Shipping Tracking\backend"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd "d:\SD card\Shipping Tracking\frontend"
npm run dev
```

### Method 2: Batch Files (Easy)

**Step 1:** Double-click `start_backend.bat`
- Opens new window with backend running on port 8000

**Step 2:** Double-click `start_frontend.ps1` or use:
```powershell
cd frontend; npm run dev
```

### Method 3: Single Terminal (Sequential)
```powershell
# Terminal 1: Start backend in background
cd backend; Start-Process -NoNewWindow python -ArgumentList "-m uvicorn app.main:app --reload"

# Terminal 2 (new): Start frontend
cd frontend; npm run dev
```

---

## Connection Verification Checklist

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:5173
- [ ] Health check returns status: `{"status":"healthy"}`
- [ ] API Docs accessible at http://localhost:8000/docs
- [ ] Vite proxy configured in `frontend/vite.config.js`
- [ ] Frontend can access backend via `/api/v1/*` URLs
- [ ] Browser DevTools shows API requests are successful
- [ ] JWT tokens stored in localStorage work
- [ ] WebSocket connection established

---

## Debugging Connection Issues

### Problem: Frontend can't reach backend

**Check list:**
1. Is backend running? 
   ```powershell
   netstat -ano | Select-String ":8000"
   ```

2. Is port 8000 open?
   ```powershell
   Test-NetConnection -ComputerName localhost -Port 8000
   ```

3. Check Vite proxy config in `frontend/vite.config.js`
4. Check browser console for errors (F12)

### Problem: CORS errors

**Solution:** Backend has CORS enabled globally in `backend/app/main.py`. If issues persist:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Problem: API returns 401 Unauthorized

**Check:**
1. User is not logged in
2. JWT token expired
3. Token not in localStorage

**Solution:** Login first at `http://localhost:5173/login`

### Problem: WebSocket connection fails

**Check:**
1. Backend is running
2. Redis is running (for pub/sub)
3. Check browser console for errors

---

## Performance Tips

1. **Keep backend running** while developing frontend
2. **Use Vite proxy** for API calls (not direct localhost:8000)
3. **Enable backend hot-reload:**
   ```powershell
   python -m uvicorn app.main:app --reload
   ```

4. **Enable frontend hot-reload:** (automatic with `npm run dev`)

5. **Monitor logs:**
   ```powershell
   # Backend logs appear in the terminal
   # Frontend logs appear in browser console
   ```

---

## Next Steps

1. ✅ Backend running on port 8000
2. ✅ Frontend running on port 5173
3. ✅ Connection configured
4. **→ Open http://localhost:5173 in browser**
5. **→ Test login and create a shipment**
6. **→ Monitor DevTools Network tab for API calls**

---

**All systems connected and ready to go!** 🚀
