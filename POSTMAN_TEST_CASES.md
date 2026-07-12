# Postman Test Cases - Student Module

Base URL: http://localhost:5000

---

## Postman Environment Setup

Create a Postman environment called "Placement Portal" with these variables:
- base_url = http://localhost:5000
- student_token = (auto-filled after login)

After login, add this Test script to auto-save token:
```
const json = pm.response.json();
if (json.access_token) {
    pm.environment.set("student_token", json.access_token);
}
```

---

## 1. Student Registration

POST /api/auth/register/student
Content-Type: application/json

Body:
{
  "name": "Amit Dole",
  "email": "amit@test.com",
  "password": "password123",
  "branch": "Computer Science",
  "cgpa": 8.5,
  "year": 2025,
  "phone": "9876543210"
}

Expected: 201 { "message": "Student registered successfully" }

Test Cases:
- Missing cgpa field -> 400 "Missing required fields"
- Duplicate email  -> 400 "Email already registered"
- Valid data       -> 201

---

## 2. Student Login

POST /api/auth/login
Content-Type: application/json

Body:
{
  "email": "amit@test.com",
  "password": "password123"
}

Expected: 200 { "access_token": "...", "user": { "role": "student" } }

Test Cases:
- Wrong password     -> 401 "Invalid credentials"
- Inactive account   -> 403 "Account is inactive."
- Non-student role   -> login succeeds but frontend blocks
- Valid credentials  -> 200 with token

---

## 3. Get Dashboard

GET /api/student/dashboard
Authorization: Bearer {{student_token}}

Expected: 200 {
  "name": "...", "email": "...", "branch": "...",
  "cgpa": 8.5, "year": 2025, "phone": "...", "resume": null,
  "total_applications": 0, "shortlisted": 0, "selected": 0, "rejected": 0
}

Test Cases:
- No token        -> 401
- Company token   -> 403 Unauthorized
- Valid token     -> 200 with stats

---

## 4. Get Profile

GET /api/student/profile
Authorization: Bearer {{student_token}}

Expected: 200 { "id": 1, "name": "...", "email": "...", "branch": "...", ... }

---

## 5. Update Profile

PUT /api/student/profile
Authorization: Bearer {{student_token}}
Content-Type: application/json

Body:
{
  "name": "Amit D",
  "phone": "9876543210",
  "cgpa": 8.7,
  "branch": "Computer Science",
  "year": 2025
}

Expected: 200 { "message": "Profile updated successfully" }

Test Cases:
- phone = "abc"      -> 400 "Phone must be 10-15 digits"
- cgpa = 11          -> 400 "CGPA must be between 0 and 10"
- branch = ""        -> 400 "Branch cannot be empty"
- year = 1990        -> 400 "Please enter a valid graduation year"
- Valid data         -> 200

---

## 6. Upload Resume

POST /api/student/resume
Authorization: Bearer {{student_token}}
Content-Type: multipart/form-data

Form Data Key: resume (type = File), Value = select a .pdf file

Expected: 200 { "message": "Resume uploaded successfully", "filename": "student_1_resume.pdf" }

Test Cases:
- No file in request          -> 400 "No file part in the request"
- .jpg file                   -> 400 "Only PDF, DOC, DOCX files are allowed"
- File > 5MB                  -> 413
- Valid .pdf                  -> 200
- Upload second time (replace)-> 200, old file removed

---

## 7. View Available Drives

GET /api/student/drives
Authorization: Bearer {{student_token}}

Expected: 200 [ { "id": 1, "company_name": "...", "job_title": "...", "is_eligible": true, ... } ]

With Filters (query params):
- ?search=software
- ?branch=Computer Science
- ?year=2025
- ?min_cgpa=7.0
- ?search=tech&branch=Computer Science&year=2025

Test Cases:
- No auth            -> 401
- Company token      -> 403
- Expired deadline   -> drive not shown
- Blacklisted company-> drive not shown
- Open valid drive   -> shown with is_eligible flag

---

## 8. Get Drive Detail

GET /api/student/drives/1
Authorization: Bearer {{student_token}}

Expected: 200 { "id": 1, ..., "already_applied": false, "is_eligible": true }

Test Cases:
- Non-existent ID   -> 404 "Drive not found"
- Drive not open    -> 400 "This drive is not available"
- Valid ID          -> 200

---

## 9. Apply to Drive

POST /api/student/drives/1/apply
Authorization: Bearer {{student_token}}
Content-Type: application/json
Body: {}

Expected: 201 { "message": "Application submitted successfully", "application_id": 1 }

Eligibility Test Cases:
- Branch mismatch          -> 400 "Your branch (X) does not match the required branch (Y)"
- CGPA below minimum       -> 400 "Your CGPA (X) is below the minimum required (Y)"
- Year mismatch            -> 400 "Your graduation year (X) does not match the required year (Y)"
- Deadline passed          -> 400 "Application deadline has passed"
- Drive not open           -> 400 "This drive is not accepting applications right now"
- Company blacklisted      -> 400 "This company is not available"
- Account inactive         -> 403 "Your account is inactive"
- All conditions met       -> 201

---

## 10. Duplicate Application Prevention

POST /api/student/drives/1/apply (submit second time)
Authorization: Bearer {{student_token}}

Expected: 409 { "error": "You have already applied to this drive" }

Steps:
1. Apply to drive 1 -> 201
2. Apply to drive 1 again -> 409

---

## 11. My Applications

GET /api/student/applications
Authorization: Bearer {{student_token}}

Expected: 200 [
  {
    "application_id": 1,
    "company_name": "TechCorp",
    "job_title": "Software Engineer",
    "applied_at": "2026-07-12 18:00",
    "status": "applied",
    "drive_id": 1,
    "interview_date": null
  }
]

Test Cases:
- No applications           -> []
- After applying            -> list with one entry
- After company shortlists  -> interview_date appears (if set)

---

## 12. Placement History

GET /api/student/history
GET /api/student/history?sort=latest
GET /api/student/history?sort=oldest
Authorization: Bearer {{student_token}}

Expected: 200 {
  "applied": [...],
  "shortlisted": [...],
  "selected": [...],
  "rejected": [...]
}

Test Cases:
- Empty history     -> all 4 arrays are []
- After applying    -> entry in applied[]
- After shortlist   -> entry moves to shortlisted[]
- After select      -> entry moves to selected[]
- After reject      -> entry moves to rejected[]
- sort=oldest       -> older entries first in each array

---

## Full End-to-End Flow

1.  POST /api/auth/register/student         <- register
2.  POST /api/auth/login                    <- login (save token)
3.  GET  /api/student/dashboard             <- view stats
4.  GET  /api/student/profile               <- view profile
5.  PUT  /api/student/profile               <- update profile
6.  POST /api/student/resume                <- upload resume (multipart)
7.  GET  /api/student/drives                <- browse drives
8.  GET  /api/student/drives?search=soft    <- search
9.  GET  /api/student/drives/1              <- view detail
10. POST /api/student/drives/1/apply        <- apply
11. POST /api/student/drives/1/apply        <- duplicate -> 409
12. GET  /api/student/applications          <- my applications
13. GET  /api/student/history               <- history
14. GET  /api/student/history?sort=oldest   <- sorted history

-- Company side (to test status updates) --
15. POST /api/auth/login (company creds)    <- login as company
16. PUT  /api/company/applications/1/status
    Body: {"status": "shortlisted", "interview_date": "2026-08-01"}
17. Switch back to student token
18. GET  /api/student/applications          <- interview_date now populated
19. GET  /api/student/history               <- student now in shortlisted[]
20. PUT  /api/company/applications/1/status Body: {"status": "selected"}
21. GET  /api/student/history               <- student now in selected[]
