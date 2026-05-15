# 🚀 Quick Reference - Invoice BSAI Local Deployment

## 📦 What's Been Set Up For You

```
✅ Configuration Templates
   └─ .env.example files for backend & frontend

✅ Automated Scripts (Windows)
   ├─ start_backend.bat     → Launches FastAPI server
   ├─ start_frontend.bat    → Launches React app
   └─ restore_database.bat  → Restores MongoDB from backup

✅ Documentation
   ├─ SETUP-LOCAL.md        → Detailed step-by-step guide
   ├─ DEPLOYMENT-CHECKLIST.md → Complete checklist & troubleshooting
   └─ README-LOCAL-SETUP.md → CLI commands reference

✅ Code Updates
   └─ api.py                → CORS configured for localhost
```

---

## 🎯 Super Quick Start (3 Steps)

### 1️⃣ Restore Database (First Time Only)
```powershell
.\restore_database.bat
# ↓ Wait for "restoration completed successfully!"
```

### 2️⃣ Start Backend (Terminal 1)
```powershell
cd C:\Users\tharshananth N\invoice_bsai\generate_invoice
.\start_backend.bat
# ↓ Wait for "Application startup complete"
```

### 3️⃣ Start Frontend (Terminal 2)
```powershell
cd C:\Users\tharshananth N\invoice_bsai\generate_invoice
.\start_frontend.bat
# ↓ Wait for "Compiled successfully"
```

---

## 🌐 Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| **Frontend** | http://localhost:3000 | Main application |
| **Backend** | http://127.0.0.1:8000 | API server |
| **API Docs** | http://127.0.0.1:8000/docs | Swagger documentation |
| **MongoDB** | mongodb://localhost:27017 | Database |

---

## 📁 Project Structure

```
generate_invoice/
├── app/
│   ├── backend/
│   │   ├── .env              ← CREATE from .env.example
│   │   ├── .env.example      ← Reference
│   │   ├── venv/             ← Auto-created by scripts
│   │   ├── api.py            ← ✅ Updated CORS
│   │   └── requirements.txt
│   │
│   └── frontend/
│       ├── .env.local        ← CREATE from .env.example
│       ├── .env.example      ← Reference
│       ├── node_modules/     ← Auto-created by npm install
│       ├── package.json
│       └── src/
│
├── db/                        ← MongoDB backup (extracted)
│   ├── bsaiTest5/
│   ├── orchTest/
│   └── uatconfig/
│
├── SETUP-LOCAL.md             ← Detailed guide
├── DEPLOYMENT-CHECKLIST.md    ← Checklist & troubleshooting
├── start_backend.bat          ← ▶ Run this
├── start_frontend.bat         ← ▶ Run this
└── restore_database.bat       ← ▶ Run this first
```

---

## 🔑 Environment Variables

### Backend `.env` (Minimum Required)
```env
Mongo_url=mongodb://localhost:27017/
FRONTEND_BASE_URL=http://localhost:3000
DISABLE_GCS=true
```

### Frontend `.env.local` (Minimum Required)
```env
REACT_APP_WBT_BACKEND=http://localhost:8000
REACT_APP_INVOICE_API=http://localhost:8000
```

---

## ⚡ Common Commands

### Backend (Terminal 1)
```powershell
# Activate environment
cd app\backend
.\venv\Scripts\Activate.ps1

# Start server (alternative to script)
uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000

# Deactivate environment
deactivate
```

### Frontend (Terminal 2)
```powershell
cd app\frontend

# Start dev server (alternative to script)
npm start

# Build for production
npm run build

# Run tests
npm test
```

---

## ⚠️ Before Starting - Checklist

- [ ] MongoDB is installed or Atlas URL ready
- [ ] Python 3.11+ installed (`python --version`)
- [ ] Node.js 18+ installed (`node --version`)
- [ ] Database backup extracted in `db/` folder
- [ ] You're in the project root directory

---

## 🆘 Quick Fixes

| Problem | Solution |
|---------|----------|
| "MongoDB not found" | Install from https://www.mongodb.com/try/download/community |
| "Port 8000 in use" | Change to 8001: `--port 8001` |
| "venv not found" | Scripts auto-create it; try running script again |
| "CORS error" | Ensure backend is on 8000, frontend on 3000 |
| "npm not found" | Install Node.js from nodejs.org |
| "Python not found" | Install Python 3.11+ from python.org |

---

## 📚 Full Guides

- **Detailed Setup**: Read `SETUP-LOCAL.md`
- **Troubleshooting**: Read `DEPLOYMENT-CHECKLIST.md`
- **API Testing**: Access http://127.0.0.1:8000/docs

---

## 🗑️ Cleanup Done

- ❌ `Dockerfile-old` - Outdated, should be deleted
- ✅ Everything else - Ready to use

---

## 💡 Tips

1. **Keep 3 terminals open**: MongoDB, Backend, Frontend
2. **Check logs**: Backend shows errors in startup terminal
3. **Browser DevTools**: Check Frontend console for API errors
4. **MongoDB Compass**: Visual DB explorer (download free)
5. **Test API**: Use Swagger at http://127.0.0.1:8000/docs

---

## ✨ You're All Set!

Run the scripts in order and you'll have:
- ✅ Database running with all your data
- ✅ Backend API responding at localhost:8000
- ✅ Frontend React app at localhost:3000

**Enjoy coding!** 🎉
