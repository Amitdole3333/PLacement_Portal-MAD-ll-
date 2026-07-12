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
from backend.extensions import db


EXPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')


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
        return filename
    except Exception as e:
        print(f"[CSV Export] Error generating CSV for student {student_id}: {e}")
        return None
