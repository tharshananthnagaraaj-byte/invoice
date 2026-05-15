# Local Deployment - Cleanup & Files Created

## ✅ Files Created for Local Development

### Configuration Files
- `app/backend/.env.example` - Reference template for backend environment variables
- `app/frontend/.env.example` - Reference template for frontend environment variables

### Documentation
- `SETUP-LOCAL.md` - Complete step-by-step setup guide

### Startup Scripts (Windows)
- `start_backend.bat` - Automated backend startup script
- `start_frontend.bat` - Automated frontend startup script
- `restore_database.bat` - MongoDB database restoration script

### Code Changes
- `app/backend/api.py` - Updated CORS for local development

---

## 🗑️ Files to Remove

### Outdated Docker Files
- `app/Dockerfile-old` - **OUTDATED** - Uses incorrect paths and old structure
  - ❌ References `Invoice-Backend/` (doesn't exist)
  - ❌ References old `frontend_build` naming
  - ❌ Uses Node 18 (current uses Node 22)

**Remove it with**:
```powershell
Remove-Item -Path "app/Dockerfile-old" -Force
```

---

## 📋 Quick Start Checklist

### Before You Begin
- [ ] MongoDB installed or Atlas URI available
- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] Database backup extracted (`db/` folder)

### Step 1: Restore Database
```powershell
.\restore_database.bat
```
Wait for: ✓ "Database restoration completed successfully!"

### Step 2: Start Backend (Terminal 1)
```powershell
.\start_backend.bat
```
Wait for: ✓ "Application startup complete" at http://127.0.0.1:8000/docs

### Step 3: Start Frontend (Terminal 2)
```powershell
.\start_frontend.bat
```
Wait for: ✓ "Compiled successfully" at http://localhost:3000

### Step 4: Access Application
- Frontend: http://localhost:3000
- Backend API Docs: http://localhost:8000/docs

---

## 🔧 Manual Environment Setup (If Not Using Scripts)

### Backend
```powershell
cd app\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your MongoDB URL
uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000
```

### Frontend
```powershell
cd app\frontend
npm install
copy .env.example .env.local
# Edit .env.local if needed
npm start
```

---

## ⚠️ Important Notes

1. **MongoDB Connection**
   - Local: `mongodb://localhost:27017/`
   - Cloud (Atlas): Update `Mongo_url` in `.env` with your URI

2. **Environment Variables**
   - Never commit `.env` files to git
   - Use `.env.example` as reference only
   - Required fields:
     - `Mongo_url` - MongoDB connection string
     - `BREVO_API_KEY` - Email service (get from your team)
     - `EMAIL_FROM` - Sender email address

3. **CORS Configuration**
   - Updated for local development
   - Change back to regex pattern for production
   - Update `allow_origins` list for deployment domains

4. **Port Usage**
   - Backend: 8000
   - Frontend: 3000
   - MongoDB: 27017
   - Change if conflicts with existing services

---

## 🆘 Troubleshooting

### MongoDB Connection Failed
```
Error: ServerSelectionTimeoutError
```
- [ ] Ensure MongoDB is running: `mongod`
- [ ] Check connection string in `.env`
- [ ] Use MongoDB Compass to verify connection

### CORS Errors in Browser
```
Access to XMLHttpRequest blocked by CORS policy
```
- [ ] Verify backend is running on port 8000
- [ ] Check `FRONTEND_BASE_URL` in backend `.env`
- [ ] Verify `REACT_APP_WBT_BACKEND` in frontend `.env.local`

### Port Already in Use
```
Address already in use
```
- [ ] Kill existing process: `netstat -ano | findstr :8000`
- [ ] Or use different port: `--port 8001`

### Missing Dependencies
```
ModuleNotFoundError / npm ERR!
```
- [ ] Backend: Ensure venv is activated
- [ ] Backend: Run `pip install -r requirements.txt`
- [ ] Frontend: Run `npm install`

---

## 📞 Support

For issues related to:
- **Backend/API**: Contact backend team
- **Frontend/UI**: Contact frontend team
- **Database**: Contact DB admin
- **Deployment**: Contact DevOps team
