"""
tasks/reminder.py
-----------------
Daily deadline reminder task.
Scheduled via Celery beat to run at 8:00 AM every day.

Finds all open placement drives with deadlines in the next 3 days,
then emails eligible students who haven't applied yet.

If MAIL_SERVER is not configured, logs the email to console instead of sending.
This means you can test the logic without SMTP credentials.
"""

from datetime import datetime, timedelta
from backend.celery_worker import celery
from backend.models import PlacementDrive, Student, Application, User
from backend.extensions import mail
from flask_mail import Message
from flask import current_app


def _send_or_log(subject, recipients, body_html):
    """
    Send an email if MAIL_SERVER is configured, otherwise print to console.
    This isolates SMTP from business logic completely.
    """
    if current_app.config.get('MAIL_SERVER'):
        try:
            msg = Message(subject=subject, recipients=recipients, html=body_html)
            mail.send(msg)
        except Exception as e:
            print(f"[Mail] Failed to send to {recipients}: {e}")
    else:
        # No SMTP configured — log to console for testing
        print(f"\n[Mail - CONSOLE ONLY] To: {recipients}")
        print(f"Subject: {subject}")
        print(f"Body: {body_html}\n")


@celery.task(name='backend.tasks.reminder.send_deadline_reminders')
def send_deadline_reminders():
    """
    Send reminder emails to students for drives expiring within 3 days.
    """
    now = datetime.utcnow()
    upcoming = now + timedelta(days=3)

    # Get open drives with deadlines approaching
    drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'open',
        PlacementDrive.application_deadline > now,
        PlacementDrive.application_deadline <= upcoming
    ).all()

    if not drives:
        print("[Reminder] No upcoming drive deadlines in next 3 days.")
        return "No reminders needed."

    sent_count = 0

    for drive in drives:
        # Find students who are eligible but haven't applied
        students = Student.query.filter_by(
            branch=drive.eligible_branch,
            year=drive.eligible_year
        ).all()

        for student in students:
            # skip if not active
            if not student.user.is_active:
                continue

            # skip if CGPA doesn't qualify
            if student.cgpa < drive.minimum_cgpa:
                continue

            # skip if already applied
            already_applied = Application.query.filter_by(
                student_id=student.id,
                drive_id=drive.id
            ).first()
            if already_applied:
                continue

            days_left = (drive.application_deadline - now).days + 1
            subject = f"Reminder: {drive.company.company_name} application closing in {days_left} day(s)!"
            body = f"""
            <p>Hi {student.user.name},</p>
            <p>This is a reminder that the placement drive for <strong>{drive.company.company_name}</strong>
            is closing on <strong>{drive.application_deadline.strftime('%Y-%m-%d')}</strong>
            ({days_left} day(s) from now).</p>
            <p><strong>Job Title:</strong> {drive.job_title}</p>
            <p>Log in to the Placement Portal to apply before the deadline.</p>
            <p>Good luck!</p>
            <p>— Placement Cell</p>
            """

            _send_or_log(subject, [student.user.email], body)
            sent_count += 1

    print(f"[Reminder] Sent {sent_count} reminder email(s).")
    return f"Sent {sent_count} reminders."
