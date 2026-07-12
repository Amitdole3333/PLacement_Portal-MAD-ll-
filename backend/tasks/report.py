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
from backend.models import Student, Company, PlacementDrive, Application
from backend.extensions import mail
from flask_mail import Message
from flask import current_app, render_template
from datetime import datetime


def _send_or_log(subject, recipients, body_html):
    """Send email or log to console if SMTP not configured."""
    if current_app.config.get('MAIL_SERVER'):
        try:
            msg = Message(subject=subject, recipients=recipients, html=body_html)
            mail.send(msg)
        except Exception as e:
            print(f"[Report Mail] Failed: {e}")
    else:
        print(f"\n[Report Mail - CONSOLE ONLY] To: {recipients}")
        print(f"Subject: {subject}")
        print(f"Body preview: {body_html[:500]}...\n")


@celery.task(name='backend.tasks.report.send_monthly_report')
def send_monthly_report():
    """
    Generate and email the monthly placement activity report to admin.
    """
    now = datetime.utcnow()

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
    except Exception as e:
        print(f"[Report] Template rendering failed: {e}")
        # Fallback plain text if template fails
        html_body = f"<p>Monthly Report — {stats['report_date']}</p><pre>{stats}</pre>"

    admin_email = current_app.config.get('ADMIN_EMAIL', 'admin@portal.com')
    subject = f"Placement Portal — Monthly Report ({stats['report_date']})"

    _send_or_log(subject, [admin_email], html_body)
    print(f"[Report] Monthly report generated and sent to {admin_email}.")
    return stats
