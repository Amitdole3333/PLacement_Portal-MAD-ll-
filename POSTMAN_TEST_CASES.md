# Postman Test Cases - Placement Portal

Base URL: `http://localhost:5000`

## ⚙️ Postman Environment Setup
Create a Postman environment with these variables:
- `base_url` = `http://localhost:5000`
- `admin_token` = (Auto-filled on admin login)
- `company_token` = (Auto-filled on company login)
- `student_token` = (Auto-filled on student login)

Use this script in the **Tests** tab of your Login requests to auto-save tokens:
```javascript
const json = pm.response.json();
if (json.access_token && json.user.role === 'admin') pm.environment.set("admin_token", json.access_token);
if (json.access_token && json.user.role === 'company') pm.environment.set("company_token", json.access_token);
if (json.access_token && json.user.role === 'student') pm.environment.set("student_token", json.access_token);
```

---

## 1. Authentication
**Admin Login**
- `POST /api/auth/login`
- Body: `{"email": "admin@test.com", "password": "admin"}` (Assuming admin created via `create_admin.py`)
- Expected: 200 OK + token

**Company Registration**
- `POST /api/auth/register/company`
- Body: `{"company_name": "TechCorp", "hr_name": "John", "hr_email": "hr@techcorp.com", "password": "password", "website": "techcorp.com", "description": "Tech firm"}`
- Expected: 201 Created

**Student Registration**
- `POST /api/auth/register/student`
- Body: `{"name": "Amit Dole", "email": "amit@test.com", "password": "password", "branch": "Computer Science", "cgpa": 8.5, "year": 2025, "phone": "9876543210"}`
- Expected: 201 Created

---

## 2. Admin Module
*All admin requests require `Authorization: Bearer {{admin_token}}`*

**Dashboard (Cached for 5 mins)**
- `GET /api/admin/dashboard`
- Expected: 200 OK with statistics. *Note: Second request within 5 mins returns instantly from Redis cache.*

**Approve Company**
- `PUT /api/admin/company/1/approve`
- Expected: 200 OK. *Cache is invalidated.*

**Approve Placement Drive**
- `PUT /api/admin/drive/1/approve`
- Expected: 200 OK. *Note: Fails with 400 if deadline is in the past.*

---

## 3. Company Module
*All company requests require `Authorization: Bearer {{company_token}}`*

**Dashboard (Cached for 3 mins)**
- `GET /api/company/dashboard`
- Expected: 200 OK. *Note: Second request within 3 mins returns from Redis cache.*

**Create Placement Drive**
- `POST /api/company/drives`
- Body: `{"job_title": "SDE", "job_description": "Dev", "eligible_branch": "Computer Science", "minimum_cgpa": 7.0, "eligible_year": 2025, "application_deadline": "2026-12-31"}`
- Expected: 201 Created. *Dashboard cache is invalidated.*

**Update Application Status (Shortlist with Interview Date)**
- `PUT /api/company/applications/1/status`
- Body: `{"status": "shortlisted", "interview_date": "2026-08-01"}`
- Expected: 200 OK

---

## 4. Student Module
*All student requests require `Authorization: Bearer {{student_token}}`*

**View Available Drives (Cached for 3 mins)**
- `GET /api/student/drives`
- Expected: 200 OK. *Second request returns from cache. Applying filters (?search=X) bypasses cache.*

**Apply to Drive**
- `POST /api/student/drives/1/apply`
- Expected: 201 Created. *Cache invalidated.*
- *Test Duplicate*: Send again -> Expected: 409 Conflict "You have already applied".
- *Test Eligibility*: Apply to a drive where CGPA requirement isn't met -> Expected: 400 Bad Request.

---

## 5. CSV Export (Background Task)
**Trigger Export**
- `POST /api/student/export`
- Auth: Bearer {{student_token}}
- Expected: 202 Accepted. Returns a task ID. Celery generates the file in `backend/exports/`.

**Download Export**
- `GET /api/student/export/download`
- Auth: Bearer {{student_token}}
- Expected: 200 OK. File attachment downloaded as `.csv`.

---

## 6. Monthly Report (Celery Task & Email)
**Trigger Monthly Report Manually**
- `POST /api/admin/report/monthly`
- Auth: Bearer {{admin_token}}
- Expected: 202 Accepted.
- *Test*: Check the Celery worker console. It will log the HTML email if SMTP isn't configured, or send it if configured.

---

## 7. Daily Reminder (Celery Beat Task)
- **Automatic Execution**: Celery beat runs this at 8:00 AM daily.
- **Manual Test via Python Shell**:
  1. `cd backend`
  2. `python`
  3. `>>> from backend.app import create_app`
  4. `>>> from backend.tasks.reminder import send_deadline_reminders`
  5. `>>> app = create_app()`
  6. `>>> with app.app_context(): send_deadline_reminders()`
- Expected: It will find drives expiring in 3 days and print the reminder emails to console (or send them if SMTP is set).

---

## 8. Caching Verification
To test if caching works:
1. Hit `GET /api/admin/dashboard`. Note the time.
2. Directly modify the database (or add a student).
3. Hit `GET /api/admin/dashboard` again. The stats will NOT change (they are served from cache).
4. Hit `PUT /api/admin/company/1/approve` (this invalidates the cache).
5. Hit `GET /api/admin/dashboard` again. The stats WILL update.
