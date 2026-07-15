# Project Structure - Placement Portal

```text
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
