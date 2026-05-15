# Local Deployment Guide - Invoice BSAI

This guide covers setting up both **Backend (FastAPI)** and **Frontend (React)** locally without Docker.

## Prerequisites

- **MongoDB** installed locally or access to a MongoDB instance
- **Python 3.11+** with pip and venv
- **Node.js 18+** with npm
- **Git** (optional, for version control)

---

## Step 1: Restore MongoDB Database

### Option A: Using MongoDB Compass or mongorestore

1. **Extract the database backup** (already done):
   ```powershell
   cd C:\Users\tharshananth N\invoice_bsai\generate_invoice\db
   # Files are already extracted in subdirectories
   ```

2. **Start MongoDB locally**:
   - If installed, run: `mongod` (keep this terminal open)
   - Or use MongoDB Atlas for cloud-based MongoDB

3. **Restore databases using mongorestore**:
   ```powershell
   cd C:\Users\tharshananth N\invoice_bsai\generate_invoice\db
   
   # Restore all databases from extracted BSON files
   mongorestore --uri "mongodb://localhost:27017/" .
   ```

4. **Verify restoration** in MongoDB Compass:
   - Connect to `mongodb://localhost:27017/`
   - Check databases: `orchTest`, `uatconfig`, `bsaiTest5`, etc.

---

## Step 2: Backend Setup (FastAPI)

### 2.1 Create Python Virtual Environment

```powershell
cd app\backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
# Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2.2 Install Dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.3 Configure Environment Variables

Create `.env` file in `app/backend/`:

```bash
# Copy from .env.example and update
cp .env.example .env
```

**Edit `.env` with your settings**:
```env
Mongo_url=mongodb://localhost:27017/
provider=1
env=1
config_db_name=uatconfig
expiry_time_minutes=15
JWT_ALGORITHM=HS256
MAGIC_LINK_SECRET=brainisghtbillingmodulemagiclink
DISABLE_GCS=true
BREVO_API_KEY=your-email-api-key
EMAIL_FROM=your-email@example.com
FRONTEND_BASE_URL=http://localhost:3000
```

### 2.4 Fix CORS for Local Development

**Edit `app/backend/api.py` (around line 57)**:

Replace:
```python
app.add_middleware(
    CORSMiddleware,
    # allow_origins=origins,
    allow_origin_regex=r"^(http://localhost:(3000|8080)|https://(.*\.)?brainsightai\.com)$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

With:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 2.5 Start Backend Server

```powershell
# Make sure venv is activated
uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000
```

✅ Backend running at: **http://localhost:8000**
📚 API Docs at: **http://localhost:8000/docs**

---

## Step 3: Frontend Setup (React)

### 3.1 Create `.env.local` File

```powershell
cd app\frontend

# Copy from .env.example
cp .env.example .env.local
```

**Edit `.env.local`**:
```env
REACT_APP_WBT_BACKEND=http://localhost:8000
REACT_APP_BILL_APP_BASE_URL=http://localhost:8001
REACT_APP_INVOICE_API=http://localhost:8000
REACT_APP_ENV=development
```

### 3.2 Install Dependencies

```powershell
npm install
```

### 3.3 Start Frontend Development Server

```powershell
npm start
```

✅ Frontend running at: **http://localhost:3000**

---

## Step 4: Verify Everything Works

1. **Backend API** is running: Visit [http://localhost:8000/docs](http://localhost:8000/docs)
2. **Frontend** is running: Visit [http://localhost:3000](http://localhost:3000)
3. **MongoDB** is connected and contains data
4. **Check browser console** for any CORS or API errors

---

## Common Issues & Solutions

### Issue: MongoDB Connection Error
**Error**: `ServerSelectionTimeoutError`
- **Solution**: Ensure MongoDB is running (`mongod` command)
- Or update `Mongo_url` to your MongoDB Atlas URI

### Issue: CORS Error
**Error**: `Access to XMLHttpRequest blocked by CORS policy`
- **Solution**: Backend CORS is properly configured per Step 2.4

### Issue: Port Already in Use
**Error**: `Address already in use`
- **Solution**: Change port in startup command, e.g., `--port 8001`

### Issue: Missing Dependencies
**Error**: `ModuleNotFoundError: No module named 'fastapi'`
- **Solution**: Ensure venv is activated: `.\venv\Scripts\Activate.ps1`

---

## Startup Checklist

Use this order for starting services:

1. ✅ Start **MongoDB** (if local): 
   ```powershell
   mongod
   ```

2. ✅ Start **Backend** (in separate terminal):
   ```powershell
   cd app\backend
   .\venv\Scripts\Activate.ps1
   uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000
   ```

3. ✅ Start **Frontend** (in separate terminal):
   ```powershell
   cd app\frontend
   npm start
   ```

4. ✅ Access application: **http://localhost:3000**

---

## File Structure for Reference

```
app/
├── backend/
│   ├── .env                    # ← Create this
│   ├── .env.example            # Reference
│   ├── venv/                   # Virtual environment
│   ├── api.py
│   ├── requirements.txt
│   └── ...other files
├── frontend/
│   ├── .env.local              # ← Create this
│   ├── .env.example            # Reference
│   ├── package.json
│   ├── src/
│   └── ...other files
└── Dockerfile (not needed locally)
```

---

## Production Notes

- Remove `Dockerfile-old` (outdated)
- For production deployment, use `Dockerfile` (multi-stage build)
- Never commit `.env` files (use `.env.example`)
- Update CORS origins for production domains
- Use real MongoDB URL (e.g., MongoDB Atlas)
- Update Brevo API key for production email service
