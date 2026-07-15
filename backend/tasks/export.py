"""
tasks/export.py
---------------
Celery task for generating student placement history CSV files.
Files are saved in backend/exports/ and can be downloaded via API.
"""

import csv
import os
from datetime import datetime
from backend.celery_worker import celery
from backend.models import Student, Application
from backend.extensions import db, mail
from flask_mail import Message
from flask import current_app


EXPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'exports')

def _send_or_log(subject, recipients, body_html):
    mail_user = current_app.config.get('MAIL_USERNAME', '')
    is_smtp_configured = (
        current_app.config.get('MAIL_SERVER')
        and mail_user
        and 'your_email' not in mail_user
        and 'your_gmail' not in mail_user
    )
    if is_smtp_configured:
        try:
            msg = Message(subject=subject, recipients=recipients, html=body_html)
            mail.send(msg)
        except Exception as e:
            print(f"[Export Mail] Failed: {e}")
    else:
        print(f"\n[Export Mail - CONSOLE ONLY] To: {recipients}\nSubject: {subject}\nBody: {body_html}\n")

@celery.task(name='backend.tasks.export.generate_student_csv')
def generate_student_csv(student_id):
    """
    Generate a CSV file for the given student's application history.
    Returns the filename on success, None on failure.
    """
    os.makedirs(EXPORTS_DIR, exist_ok=True)

    student = Student.query.get(student_id)
    if not student:
        return None

    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
    filename = f"student_{student_id}_{timestamp}.csv"
    filepath = os.path.join(EXPORTS_DIR, filename)

    applications = Application.query.filter_by(student_id=student_id).all()

    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            # header row
            writer.writerow([
                'Student ID',
                'Student Name',
                'Company Name',
                'Job Title',
                'Applied Date',
                'Current Status'
            ])
            for app in applications:
                writer.writerow([
                    student.id,
                    student.user.name,
                    app.drive.company.company_name,
                    app.drive.job_title,
                    app.applied_at.strftime('%Y-%m-%d'),
                    app.status
                ])
                
        # Send notification to student
        subject = "Your Placement History Export is Ready"
        body = f"<p>Hi {student.user.name},</p><p>Your application history export has been successfully generated.</p><p>You can now download it from your dashboard.</p><p>— Placement Cell</p>"
        _send_or_log(subject, [student.user.email], body)

        return filename
    except Exception as e:
        print(f"[CSV Export] Error generating CSV for student {student_id}: {e}")
        return None
