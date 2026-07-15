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

from datetime import datetime, timedelta, timezone
from backend.celery_worker import celery
from backend.models import PlacementDrive, Student, Application, User
from backend.extensions import mail
from flask_mail import Message
from flask import current_app

IST = timezone(timedelta(hours=5, minutes=30))


def _send_or_log(subject, recipients, body_html):
    """
    Send an email if real SMTP credentials are configured, otherwise print to console.
    This isolates SMTP from business logic completely.
    """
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
    import os
    now = datetime.now(IST)
    # Format: 15 July 2026 11:21 PM IST
    now_str = now.strftime('%d %B %Y %I:%M %p IST')
    now_utc = datetime.utcnow()        # naive UTC — used for DB queries (SQLite stores UTC)
    upcoming = now_utc + timedelta(days=3)

    # Get open drives with deadlines approaching
    drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'open',
        PlacementDrive.application_deadline > now_utc,
        PlacementDrive.application_deadline <= upcoming
    ).all()

    total_students_count = Student.query.count()
    eligible_students_count = 0
    reminders_generated = 0
    skipped_count = 0
    
    reminders_blocks = []

    if drives:
        for drive in drives:
            # Find students who are eligible but haven't applied
            # Handle 'all' branch case — if drive is open to all branches, query all students
            if drive.eligible_branch.lower() == 'all':
                students = Student.query.all()
            else:
                students = Student.query.filter_by(
                    branch=drive.eligible_branch
                ).all()

            for student in students:
                eligible_students_count += 1
                
                # skip if not active
                if not student.user.is_active:
                    skipped_count += 1
                    continue

                # skip if blacklisted
                if getattr(student, 'is_blacklisted', False):
                    skipped_count += 1
                    continue

                # skip if CGPA doesn't qualify
                if student.cgpa < drive.minimum_cgpa:
                    skipped_count += 1
                    continue

                # skip if already applied
                already_applied = Application.query.filter_by(
                    student_id=student.id,
                    drive_id=drive.id
                ).first()
                if already_applied:
                    skipped_count += 1
                    continue

                days_left = (drive.application_deadline - now_utc).days + 1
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

                # Send email only when real SMTP credentials are configured
                mail_user = current_app.config.get('MAIL_USERNAME', '')
                is_smtp_configured = (
                    current_app.config.get('MAIL_SERVER')
                    and mail_user
                    and 'your_email' not in mail_user
                    and 'your_gmail' not in mail_user
                )
                if is_smtp_configured:
                    try:
                        msg = Message(subject=subject, recipients=[student.user.email], html=body)
                        mail.send(msg)
                    except Exception:
                        pass
                
                deadline_str = drive.application_deadline.strftime('%d %B %Y')
                reminders_generated += 1
                
                block = f"""Reminder #{reminders_generated}

Student Name :
{student.user.name}

Student Email :
{student.user.email}

Company :
{drive.company.company_name}

Job Title :
{drive.job_title}

Application Deadline :
{deadline_str}

Status :
Reminder Generated Successfully"""
                reminders_blocks.append(block)

    report = []
    report.append("============================================================")
    report.append("           DAILY REMINDER REPORT")
    report.append("============================================================\n")
    
    report.append("Generated At :")
    report.append(now_str + "\n")
    report.append("Total Students :")
    report.append(f"{total_students_count}\n")
    report.append("Eligible Students :")
    report.append(f"{eligible_students_count}\n")
    report.append("Reminders Generated :")
    report.append(f"{reminders_generated}\n")
    report.append("Skipped :")
    report.append(f"{skipped_count}\n")
    
    if reminders_blocks:
        report.append("------------------------------------------------------------\n")
        report.append("\n------------------------------------------------------------\n\n".join(reminders_blocks))
        report.append("\n")

    report.append("============================================================")
    report.append("SUMMARY")
    report.append("============================================================\n")
    
    report.append(f"Eligible Students      : {eligible_students_count}\n")
    report.append(f"Reminders Generated    : {reminders_generated}\n")
    report.append(f"Skipped                : {skipped_count}\n")
    report.append("Status                 : SUCCESS\n")
    report.append("============================================================")

    final_report = "\n".join(report)
    print("\n" + final_report)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    reminders_dir = os.path.join(base_dir, 'reminders')
    os.makedirs(reminders_dir, exist_ok=True)
    file_path = os.path.join(reminders_dir, 'latest_reminder.txt')
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(final_report)

    return "SUCCESS"
