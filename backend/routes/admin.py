import functools
import json
from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import User, Student, Company, PlacementDrive, Application
from backend.extensions import db, cache
from sqlalchemy import or_

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


# ---------- helper decorator ----------

def admin_required(fn):
    @functools.wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        current_user = json.loads(get_jwt_identity())
        if current_user.get('role') != 'admin':
            return jsonify({"error": "Unauthorized access. Admin role required."}), 403
        return fn(*args, **kwargs)
    return wrapper


# ---------- dashboard (cached 5 minutes) ----------

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard_stats():
    # Cache the expensive count queries for 5 minutes
    cached = cache.get('admin_dashboard')
    if cached:
        return jsonify(cached), 200

    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    pending_companies = Company.query.filter_by(approval_status='pending').count()
    pending_drives = PlacementDrive.query.filter_by(status='pending').count()
    total_applications = Application.query.count()

    stats = {
        "total_students": total_students,
        "total_companies": total_companies,
        "total_drives": total_drives,
        "pending_companies": pending_companies,
        "pending_drives": pending_drives,
        "total_applications": total_applications
    }

    cache.set('admin_dashboard', stats, timeout=300)
    return jsonify(stats), 200


# ---------- company management ----------

@admin_bp.route('/companies', methods=['GET'])
@admin_required
def get_companies():
    companies = Company.query.all()
    result = []
    for comp in companies:
        result.append({
            "id": comp.id,
            "company_name": comp.company_name,
            "hr_name": comp.hr_name,
            "hr_email": comp.hr_email,
            "approval_status": comp.approval_status,
            "is_blacklisted": comp.is_blacklisted
        })
    return jsonify(result), 200


@admin_bp.route('/company/<int:id>/approve', methods=['PUT'])
@admin_required
def approve_company(id):
    company = Company.query.get(id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.approval_status = 'approved'
    db.session.commit()
    cache.delete('admin_dashboard')  # invalidate cache
    return jsonify({"message": "Company approved successfully"}), 200


@admin_bp.route('/company/<int:id>/reject', methods=['PUT'])
@admin_required
def reject_company(id):
    company = Company.query.get(id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.approval_status = 'rejected'
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Company rejected successfully"}), 200


@admin_bp.route('/company/<int:id>/blacklist', methods=['PUT'])
@admin_required
def blacklist_company(id):
    company = Company.query.get(id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.is_blacklisted = True
    company.approval_status = 'blacklisted'
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Company blacklisted successfully"}), 200


@admin_bp.route('/company/<int:id>/activate', methods=['PUT'])
@admin_required
def activate_company(id):
    company = Company.query.get(id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.is_blacklisted = False
    company.approval_status = 'approved'
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Company activated successfully"}), 200


# ---------- placement drive management ----------

@admin_bp.route('/drives', methods=['GET'])
@admin_required
def get_drives():
    drives = PlacementDrive.query.all()
    result = []
    for drive in drives:
        result.append({
            "id": drive.id,
            "company_name": drive.company.company_name,
            "job_title": drive.job_title,
            "eligible_branch": drive.eligible_branch,
            "minimum_cgpa": drive.minimum_cgpa,
            "eligible_year": drive.eligible_year,
            "application_deadline": drive.application_deadline.strftime('%Y-%m-%d'),
            "status": drive.status
        })
    return jsonify(result), 200


@admin_bp.route('/drive/<int:id>/approve', methods=['PUT'])
@admin_required
def approve_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    from datetime import datetime
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    if drive.application_deadline < today_start:
        return jsonify({"error": "Cannot approve a drive whose deadline has already passed"}), 400

    drive.status = 'open'
    db.session.commit()
    # invalidate student drives cache since list changed
    cache.delete('student_drives')
    cache.delete('admin_dashboard')
    return jsonify({"message": "Drive approved successfully"}), 200


@admin_bp.route('/drive/<int:id>/reject', methods=['PUT'])
@admin_required
def reject_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = 'rejected'
    db.session.commit()
    cache.delete('student_drives')
    cache.delete('admin_dashboard')
    return jsonify({"message": "Drive rejected successfully"}), 200


@admin_bp.route('/drive/<int:id>/close', methods=['PUT'])
@admin_required
def close_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = 'closed'
    db.session.commit()
    cache.delete('student_drives')
    return jsonify({"message": "Drive closed successfully"}), 200

@admin_bp.route('/drive/<int:id>', methods=['DELETE'])
@admin_required
def delete_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
        
    Application.query.filter_by(drive_id=drive.id).delete(synchronize_session=False)
    db.session.delete(drive)
    db.session.commit()
    
    cache.delete('student_drives')
    cache.delete('admin_dashboard')
    return jsonify({"message": "Drive deleted successfully"}), 200


# ---------- student management ----------

@admin_bp.route('/students', methods=['GET'])
@admin_required
def get_students():
    students = Student.query.all()
    result = []
    for student in students:
        result.append({
            "id": student.id,
            "name": student.user.name,
            "email": student.user.email,
            "branch": student.branch,
            "cgpa": student.cgpa,
            "year": student.year,
            "is_active": student.user.is_active,
            "is_blacklisted": getattr(student, 'is_blacklisted', False)
        })
    return jsonify(result), 200


@admin_bp.route('/student/<int:id>/deactivate', methods=['PUT'])
@admin_required
def deactivate_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    student.user.is_active = False
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Student deactivated successfully"}), 200


@admin_bp.route('/student/<int:id>/activate', methods=['PUT'])
@admin_required
def activate_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    student.user.is_active = True
    db.session.commit()
    return jsonify({"message": "Student activated successfully"}), 200


@admin_bp.route('/student/<int:id>/blacklist', methods=['PUT'])
@admin_required
def blacklist_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    student.is_blacklisted = True
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Student blacklisted successfully"}), 200


@admin_bp.route('/student/<int:id>/unblacklist', methods=['PUT'])
@admin_required
def unblacklist_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    student.is_blacklisted = False
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Student unblacklisted successfully"}), 200


@admin_bp.route('/student/<int:id>', methods=['DELETE'])
@admin_required
def delete_student(id):
    student = Student.query.get(id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
        
    user = student.user
    # Delete applications
    Application.query.filter_by(student_id=student.id).delete()
    db.session.delete(student)
    if user:
        db.session.delete(user)
    db.session.commit()
    cache.delete('admin_dashboard')
    return jsonify({"message": "Student deleted successfully"}), 200


@admin_bp.route('/company/<int:id>', methods=['DELETE'])
@admin_required
def delete_company(id):
    company = Company.query.get(id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
        
    user = company.user
    
    # Find all drives for this company
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    drive_ids = [d.id for d in drives]
    
    if drive_ids:
        Application.query.filter(Application.drive_id.in_(drive_ids)).delete(synchronize_session=False)
        PlacementDrive.query.filter_by(company_id=company.id).delete(synchronize_session=False)
        
    db.session.delete(company)
    if user:
        db.session.delete(user)
        
    db.session.commit()
    cache.delete('admin_dashboard')
    cache.delete('student_drives')
    return jsonify({"message": "Company deleted successfully"}), 200

# ---------- placement history ----------

@admin_bp.route('/history', methods=['GET'])
@admin_required
def get_placement_history():
    applications = Application.query.all()
    result = []
    for app in applications:
        student = app.student
        drive = app.drive
        result.append({
            "id": app.id,
            "student_name": student.user.name if student and student.user else "Unknown",
            "student_email": student.user.email if student and student.user else "Unknown",
            "company_name": drive.company.company_name if drive and drive.company else "Unknown",
            "job_title": drive.job_title if drive else "Unknown",
            "status": app.status,
            "applied_at": app.applied_at.strftime('%Y-%m-%d %H:%M') if app.applied_at else ""
        })
    return jsonify(result), 200

# ---------- search ----------

@admin_bp.route('/search', methods=['GET'])
@admin_required
def search():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({"error": "Search query is missing"}), 400

    search_term = f"%{query}%"

    students = Student.query.join(User).filter(
        or_(User.name.ilike(search_term), User.email.ilike(search_term))
    ).all()

    student_results = [{
        "id": s.id,
        "name": s.user.name,
        "email": s.user.email,
        "type": "student"
    } for s in students]

    companies = Company.query.join(User).filter(
        or_(Company.company_name.ilike(search_term), User.email.ilike(search_term))
    ).all()

    company_results = [{
        "id": c.id,
        "company_name": c.company_name,
        "email": c.user.email,
        "type": "company"
    } for c in companies]

    return jsonify({
        "students": student_results,
        "companies": company_results
    }), 200


# ---------- monthly report (manual trigger) ----------

@admin_bp.route('/report/monthly', methods=['POST'])
@admin_required
def trigger_monthly_report():
    """
    Manually trigger the monthly placement report.
    The report is generated and emailed to ADMIN_EMAIL.
    """
    try:
        from backend.tasks.report import send_monthly_report
        result = send_monthly_report.delay()
        return jsonify({
            "message": "Monthly report generation started. It will be emailed to the admin.",
            "task_id": str(result.id) if hasattr(result, 'id') else "sync"
        }), 202
    except Exception as e:
        return jsonify({"error": f"Failed to trigger report: {str(e)}"}), 500

@admin_bp.route('/report/download', methods=['GET'])
@admin_required
def download_monthly_report():
    import os
    from datetime import datetime
    from flask import render_template
    from backend.models import Student, Company, PlacementDrive, Application

    now = datetime.utcnow()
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

    try:
        html_body = render_template('monthly_report.html', **stats)
    except Exception:
        html_body = f"<p>Monthly Report — {stats['report_date']}</p><pre>{stats}</pre>"

    REPORTS_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports')
    os.makedirs(REPORTS_FOLDER, exist_ok=True)
    report_filename = f"monthly_report_{now.strftime('%Y_%m')}.html"
    latest_file = os.path.join(REPORTS_FOLDER, report_filename)
    
    with open(latest_file, 'w', encoding='utf-8') as f:
        f.write(html_body)

    return send_file(
        latest_file,
        mimetype='text/html',
        as_attachment=True,
        download_name=report_filename
    )

# ---------- daily reminder (manual trigger) ----------

@admin_bp.route('/reminder/run', methods=['POST'])
@admin_required
def trigger_daily_reminder():
    """
    Manually trigger the daily reminder task for demonstration.
    Enqueues the existing send_deadline_reminders Celery task.
    """
    try:
        from backend.tasks.reminder import send_deadline_reminders
        send_deadline_reminders.delay()
        return jsonify({"message": "Daily reminder task enqueued successfully."}), 202
    except Exception as e:
        return jsonify({"error": f"Failed to enqueue reminder task: {str(e)}"}), 500
