"""
tasks/report.py
---------------
Monthly Placement Activity Report task.

Aggregates all placement statistics and emails a Bootstrap-styled
HTML report to the admin email address.

Can be triggered manually via POST /api/admin/report/monthly
or scheduled monthly via Celery beat.
"""

from backend.celery_worker import celery
from backend.models import Student, Company, PlacementDrive, Application, User
from backend.extensions import mail
from flask_mail import Message
from flask import current_app, render_template
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))


def _send_or_log(subject, recipients, body_html):
    """Send email or log to console if SMTP not configured."""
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
            print(f"[Report Mail] Failed to send: {e}")
    else:
        print(f"\n[Report Mail - CONSOLE ONLY] To: {recipients}\nSubject: {subject}\n")


@celery.task(name='backend.tasks.report.send_monthly_report')
def send_monthly_report():
    """
    Generate and email the monthly placement activity report to admin.
    """
    now = datetime.now(IST)
    # Format: 15 July 2026 11:21 PM IST
    now_str = now.strftime('%d %B %Y %I:%M %p IST')

    # Gather statistics
    stats = {
        'total_students': Student.query.count(),
        'total_companies': Company.query.count(),
        'total_drives': PlacementDrive.query.count(),
        'open_drives': PlacementDrive.query.filter_by(status='open').count(),
        'total_applications': Application.query.count(),
        'shortlisted': Application.query.filter_by(status='shortlisted').count(),
        'selected': Application.query.filter_by(status='selected').count(),
        'rejected': Application.query.filter_by(status='rejected').count(),
        'pending_companies': Company.query.filter_by(approval_status='pending').count(),
        'report_date': now.strftime('%B %Y'),
        'generated_at': now.strftime('%Y-%m-%d %H:%M UTC'),
    }

    # Render the HTML email template
    try:
        html_body = render_template('monthly_report.html', **stats)
    except Exception:
        # Fallback plain text if template fails
        html_body = f"<p>Monthly Report — {stats['report_date']}</p><pre>{stats}</pre>"

    # Save HTML report to file
    import os
    REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports')
    os.makedirs(REPORTS_DIR, exist_ok=True)
    report_filename = f"monthly_report_{now.strftime('%Y_%m')}.html"
    report_filepath = os.path.join(REPORTS_DIR, report_filename)
    try:
        with open(report_filepath, 'w', encoding='utf-8') as f:
            f.write(html_body)
    except Exception:
        pass

    admin_user = User.query.filter_by(role='admin').first()
    admin_email = admin_user.email if admin_user else current_app.config.get('ADMIN_EMAIL', 'admin@portal.com')
    subject = f"Placement Portal — Monthly Report ({stats['report_date']})"

    _send_or_log(subject, [admin_email], html_body)
    
    # Generate the text report
    text_report = f"""============================================================
           MONTHLY PLACEMENT REPORT
============================================================

Generated At :
{now_str}

Report Month :
{stats['report_date']}

Students :
{stats['total_students']}

Companies :
{stats['total_companies']}

Placement Drives :
{stats['total_drives']}

Open Drives :
{stats['open_drives']}

Applications :
{stats['total_applications']}

Selected :
{stats['selected']}

Rejected :
{stats['rejected']}

Shortlisted :
{stats['shortlisted']}

Pending Companies :
{stats['pending_companies']}

Status :
Report Generated Successfully

============================================================"""

    print("\n" + text_report)
    
    text_report_filepath = os.path.join(REPORTS_DIR, 'latest_monthly_report.txt')
    try:
        with open(text_report_filepath, 'w', encoding='utf-8') as f:
            f.write(text_report)
    except Exception:
        pass

    return stats
