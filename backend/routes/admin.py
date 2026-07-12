import functools
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import User, Student, Company, PlacementDrive, Application
from backend.extensions import db, cache
from sqlalchemy import or_

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


# ---------- helper decorator ----------

def admin_required(fn):
    @jwt_required()
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        current_user = get_jwt_identity()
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
    if drive.application_deadline <= datetime.utcnow():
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
            "is_active": student.user.is_active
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
