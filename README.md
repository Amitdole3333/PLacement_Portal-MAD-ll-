# Placement Portal — MAD-2 Project

A full-stack web application for managing campus placement drives, built with Flask (backend) and Vue 3 (frontend).

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS |
| Frontend | Vue 3, Vite, Vue Router, Axios, Bootstrap 5 |
| Database | SQLite |
| Caching | Flask-Caching (SimpleCache / Redis) |
| Background Jobs | Celery + Redis |
| Email | Flask-Mail |

---

## Project Structure

```
Placement_portal(MAD-ll)/
├── backend/
│   ├── app.py                  # Flask application factory
│   ├── config.py               # All configuration (env-driven)
│   ├── extensions.py           # db, jwt, cors, cache, mail instances
│   ├── celery_worker.py        # Celery factory + beat schedule
│   ├── create_admin.py         # Script to seed admin user
│   ├── requirements.txt
│   ├── .env.example
│   ├── models/
│   │   ├── user.py
│   │   ├── student.py
│   │   ├── company.py
│   │   ├── placement_drive.py
│   │   └── application.py
│   ├── routes/
│   │   ├── auth.py
│   │   ├── admin.py
│   │   ├── company.py
│   │   └── student.py
│   ├── services/
│   │   └── auth_service.py
│   ├── tasks/
│   │   ├── reminder.py         # Daily deadline reminder
│   │   ├── report.py           # Monthly report
│   │   └── export.py           # CSV export
│   ├── templates/
│   │   └── monthly_report.html
│   ├── uploads/resumes/        # Uploaded student resumes
│   └── exports/                # Generated CSV exports
└── frontend/
    ├── src/
    │   ├── App.vue
    │   ├── main.js
    │   ├── router/index.js
    │   └── views/
    │       ├── AdminLogin.vue
    │       ├── AdminDashboard.vue
    │       ├── CompanyApproval.vue
    │       ├── DriveApproval.vue
    │       ├── StudentManagement.vue
    │       ├── CompanyLogin.vue / Register / Dashboard / Profile / Drives / Applicants
    │       └── StudentLogin.vue / Register / Dashboard / Profile / Drives / DriveDetail / Applications / History / Export
    └── package.json
```

---

## Installation

### Prerequisites
- Python 3.10+
- Node.js 18+
- (Optional) Redis for caching and Celery

### 1. Clone the Repository
```bash
git clone https://github.com/Amitdole3333/PLacement_Portal-MAD-ll-.git
cd PLacement_Portal-MAD-ll-
```

### 2. Backend Setup
```bash
cd backend

# Create and activate virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Copy environment file and configure
copy .env.example .env
# Edit .env with your settings
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

---

## Running the Application

### Backend
```bash
# From project root
python -m flask --app backend.app run --debug
```
Backend runs at: http://localhost:5000

### Frontend
```bash
# From frontend/ directory
npm run dev
```
Frontend runs at: http://localhost:5173

### Create Admin User (first time only)
```bash
python -m backend.create_admin
```

---

## Redis Commands (Optional — for caching + Celery)

Install Redis via WSL2 or Docker on Windows:
```bash
# Docker
docker run -d -p 6379:6379 redis:alpine

# WSL2
sudo apt-get install redis-server
redis-server
```

Set in `.env`:
```
REDIS_URL=redis://localhost:6379/0
CACHE_TYPE=RedisCache
```

---

## Celery Commands

```bash
# Start Celery worker (from project root)
celery -A backend.celery_worker.celery worker --loglevel=info

# Start Celery beat (for scheduled tasks)
celery -A backend.celery_worker.celery beat --loglevel=info

# Run both together (development)
celery -A backend.celery_worker.celery worker --beat --loglevel=info
```

> **Note:** Without Redis, Celery tasks run synchronously (eagerly) so the app is fully functional for development without any worker.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `dev-secret-key` | Flask secret key |
| `JWT_SECRET_KEY` | `jwt-dev-secret-key` | JWT signing key |
| `DATABASE_URI` | SQLite in backend/ | Database connection string |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis connection |
| `CACHE_TYPE` | `SimpleCache` | Flask-Caching backend |
| `MAIL_SERVER` | `` | SMTP server (leave blank to use console logging) |
| `MAIL_PORT` | `587` | SMTP port |
| `MAIL_USE_TLS` | `true` | Use TLS |
| `MAIL_USERNAME` | `` | SMTP username |
| `MAIL_PASSWORD` | `` | SMTP password / App password |
| `MAIL_DEFAULT_SENDER` | `placement@portal.com` | Sender address |
| `ADMIN_EMAIL` | `admin@portal.com` | Admin receives monthly report |

---

## API Overview

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register/student` | Student registration |
| POST | `/api/auth/register/company` | Company registration |
| POST | `/api/auth/login` | Login (all roles) |

### Admin
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/admin/dashboard` | Stats (cached 5 min) |
| GET | `/api/admin/companies` | List all companies |
| PUT | `/api/admin/company/<id>/approve` | Approve company |
| PUT | `/api/admin/company/<id>/reject` | Reject company |
| PUT | `/api/admin/company/<id>/blacklist` | Blacklist company |
| GET | `/api/admin/drives` | List all drives |
| PUT | `/api/admin/drive/<id>/approve` | Approve drive |
| PUT | `/api/admin/drive/<id>/reject` | Reject drive |
| PUT | `/api/admin/drive/<id>/close` | Close drive |
| GET | `/api/admin/students` | List all students |
| PUT | `/api/admin/student/<id>/activate` | Activate student |
| PUT | `/api/admin/student/<id>/deactivate` | Deactivate student |
| POST | `/api/admin/report/monthly` | Trigger monthly report email |

### Company
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/company/dashboard` | Company stats |
| GET/PUT | `/api/company/profile` | View / update profile |
| GET/POST | `/api/company/drives` | List / create drives |
| GET/PUT/DELETE | `/api/company/drives/<id>` | Manage drive |
| GET | `/api/company/drives/<id>/applicants` | View applicants |
| PUT | `/api/company/applications/<id>/status` | Update status (with optional interview_date) |

### Student
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/student/dashboard` | Student stats |
| GET/PUT | `/api/student/profile` | View / update profile |
| POST | `/api/student/resume` | Upload resume |
| GET | `/api/student/drives` | Browse drives (cached 3 min) |
| GET | `/api/student/drives/<id>` | Drive detail |
| POST | `/api/student/drives/<id>/apply` | Apply to drive |
| GET | `/api/student/applications` | My applications (with interview date) |
| GET | `/api/student/history` | Placement history |
| POST | `/api/student/export` | Trigger CSV export |
| GET | `/api/student/export/download` | Download latest CSV |

---

## Future Improvements

- Replace SQLite with PostgreSQL for production
- Add pagination to all list endpoints  
- Add real-time notifications using WebSockets
- Student can upload multiple documents
- Company can bulk shortlist applicants
- Admin analytics dashboard with charts
- Mobile app using the existing REST API

---

## Developed By

Amit Dole — MAD-2 Project, IIT Madras BS in Data Science
