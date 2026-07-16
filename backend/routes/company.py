import json
import os
from flask import Blueprint, jsonify, request, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import Company, PlacementDrive, Application, Student, User
from backend.extensions import db, cache
from datetime import datetime
import functools

company_bp = Blueprint('company', __name__, url_prefix='/api/company')


# ---------- helper decorator ----------

def company_required(fn):
    @functools.wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        current_user = json.loads(get_jwt_identity())
        if current_user.get('role') != 'company':
            return jsonify({"error": "Unauthorized. Company access only."}), 403
            
        company = Company.query.filter_by(user_id=current_user['id']).first()
        if company and company.is_blacklisted:
            return jsonify({"error": "Your account has been blacklisted by the Placement Cell. Please contact the administrator."}), 403
            
        return fn(*args, **kwargs)
    return wrapper


def get_current_company():
    """Return the Company row for the logged-in user, or None."""
    current_user = json.loads(get_jwt_identity())
    return Company.query.filter_by(user_id=current_user['id']).first()


# ---------- dashboard ----------

@company_bp.route('/dashboard', methods=['GET'])
@company_required
def dashboard():
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    cache_key = f'company_dashboard_{company.id}'
    cached = cache.get(cache_key)
    if cached:
        return jsonify(cached), 200

    total_drives = PlacementDrive.query.filter_by(company_id=company.id).count()

    # collect all application ids for this company's drives
    drive_ids = [d.id for d in PlacementDrive.query.filter_by(company_id=company.id).all()]

    total_applications = Application.query.filter(Application.drive_id.in_(drive_ids)).count()
    pending = Application.query.filter(Application.drive_id.in_(drive_ids), Application.status == 'applied').count()
    shortlisted = Application.query.filter(Application.drive_id.in_(drive_ids), Application.status == 'shortlisted').count()
    selected = Application.query.filter(Application.drive_id.in_(drive_ids), Application.status == 'selected').count()

    stats = {
        "company_name": company.company_name,
        "approval_status": company.approval_status,
        "total_drives": total_drives,
        "total_applications": total_applications,
        "pending_applications": pending,
        "shortlisted": shortlisted,
        "selected": selected
    }
    
    cache.set(cache_key, stats, timeout=180)
    return jsonify(stats), 200


# ---------- profile ----------

@company_bp.route('/profile', methods=['GET'])
@company_required
def get_profile():
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    return jsonify({
        "id": company.id,
        "company_name": company.company_name,
        "hr_name": company.hr_name,
        "hr_email": company.hr_email,
        "website": company.website,
        "description": company.description,
        "approval_status": company.approval_status,
        "is_blacklisted": company.is_blacklisted
    }), 200


@company_bp.route('/profile', methods=['PUT'])
@company_required
def update_profile():
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    data = request.get_json()

    # don't let them touch approval_status or is_blacklisted
    if 'company_name' in data:
        if not data['company_name'].strip():
            return jsonify({"error": "Company name cannot be empty"}), 400
        company.company_name = data['company_name'].strip()

    if 'hr_name' in data:
        if not data['hr_name'].strip():
            return jsonify({"error": "HR name cannot be empty"}), 400
        company.hr_name = data['hr_name'].strip()

    if 'hr_email' in data:
        if not data['hr_email'].strip():
            return jsonify({"error": "HR email cannot be empty"}), 400
        company.hr_email = data['hr_email'].strip()

    if 'website' in data:
        company.website = data['website'].strip()

    if 'description' in data:
        company.description = data['description'].strip()

    try:
        db.session.commit()
        return jsonify({"message": "Profile updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to update profile"}), 500


# ---------- placement drives ----------

@company_bp.route('/drives', methods=['GET'])
@company_required
def get_drives():
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    drives = PlacementDrive.query.filter_by(company_id=company.id).order_by(PlacementDrive.created_at.desc()).all()
    result = []
    for d in drives:
        app_count = Application.query.filter_by(drive_id=d.id).count()
        result.append({
            "id": d.id,
            "job_title": d.job_title,
            "eligible_branch": d.eligible_branch,
            "minimum_cgpa": d.minimum_cgpa,
            "eligible_year": d.eligible_year,
            "application_deadline": d.application_deadline.strftime('%Y-%m-%d'),
            "status": d.status,
            "created_at": d.created_at.strftime('%Y-%m-%d'),
            "application_count": app_count
        })
    return jsonify(result), 200


@company_bp.route('/drives', methods=['POST'])
@company_required
def create_drive():
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    if company.approval_status != 'approved':
        return jsonify({"error": "Only approved companies can create placement drives"}), 403

    if company.is_blacklisted:
        return jsonify({"error": "Your account has been blacklisted"}), 403

    data = request.get_json()
    required = ['job_title', 'job_description', 'eligible_branch', 'application_deadline']
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"{field} is required"}), 400

    # deadline must be in the future (compare dates only to avoid timezone issues)
    try:
        deadline = datetime.strptime(data['application_deadline'], '%Y-%m-%d')
    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    if deadline < today_start:
        return jsonify({"error": "Application deadline must be in the future"}), 400

    try:
        min_cgpa = float(data.get('minimum_cgpa', 0))
    except (ValueError, TypeError):
        return jsonify({"error": "minimum_cgpa must be a number"}), 400

    # eligible_year: accept from payload (0 means all years)
    try:
        eligible_year = int(data.get('eligible_year', 0))
    except (ValueError, TypeError):
        eligible_year = 0

    new_drive = PlacementDrive(
        company_id=company.id,
        job_title=data['job_title'].strip(),
        job_description=data['job_description'].strip(),
        eligible_branch=data['eligible_branch'].strip(),
        minimum_cgpa=min_cgpa,
        eligible_year=eligible_year,
        application_deadline=deadline,
        status='pending'  # admin needs to approve before it goes live
    )

    db.session.add(new_drive)
    db.session.commit()
    cache.delete(f'company_dashboard_{company.id}')
    cache.delete('admin_dashboard')
    return jsonify({"message": "Placement drive created successfully. Pending admin approval.", "id": new_drive.id}), 201


@company_bp.route('/drives/<int:drive_id>', methods=['GET'])
@company_required
def get_drive(drive_id):
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    return jsonify({
        "id": drive.id,
        "job_title": drive.job_title,
        "job_description": drive.job_description,
        "eligible_branch": drive.eligible_branch,
        "minimum_cgpa": drive.minimum_cgpa,
        "eligible_year": drive.eligible_year,
        "application_deadline": drive.application_deadline.strftime('%Y-%m-%d'),
        "status": drive.status,
        "created_at": drive.created_at.strftime('%Y-%m-%d')
    }), 200


@company_bp.route('/drives/<int:drive_id>', methods=['PUT'])
@company_required
def update_drive(drive_id):
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    # don't allow editing closed/rejected drives
    if drive.status in ('closed', 'rejected'):
        return jsonify({"error": "Cannot edit a closed or rejected drive"}), 400

    data = request.get_json()

    if 'job_title' in data:
        if not data['job_title'].strip():
            return jsonify({"error": "Job title cannot be empty"}), 400
        drive.job_title = data['job_title'].strip()

    if 'job_description' in data:
        drive.job_description = data['job_description'].strip()

    if 'eligible_branch' in data:
        drive.eligible_branch = data['eligible_branch'].strip()

    if 'minimum_cgpa' in data:
        try:
            drive.minimum_cgpa = float(data['minimum_cgpa'])
        except (ValueError, TypeError):
            return jsonify({"error": "minimum_cgpa must be a number"}), 400



    if 'application_deadline' in data:
        try:
            deadline = datetime.strptime(data['application_deadline'], '%Y-%m-%d')
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        if deadline < today_start:
            return jsonify({"error": "Application deadline must be in the future"}), 400
        drive.application_deadline = deadline

    try:
        db.session.commit()
        return jsonify({"message": "Drive updated successfully"}), 200
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update drive"}), 500


@company_bp.route('/drives/<int:drive_id>', methods=['DELETE'])
@company_required
def delete_drive(drive_id):
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    # Cascade delete all dependent applications
    Application.query.filter_by(drive_id=drive.id).delete(synchronize_session=False)

    db.session.delete(drive)
    db.session.commit()
    cache.delete(f'company_dashboard_{company.id}')
    cache.delete('admin_dashboard')
    cache.delete('student_drives')
    return jsonify({"message": "Drive deleted successfully"}), 200


# ---------- applicants ----------

@company_bp.route('/drives/<int:drive_id>/applicants', methods=['GET'])
@company_required
def get_applicants(drive_id):
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"error": "Drive not found"}), 404

    applications = Application.query.filter_by(drive_id=drive.id).all()
    result = []
    for app in applications:
        student = app.student
        user = student.user
        result.append({
            "application_id": app.id,
            "student_id": student.id,
            "name": user.name,
            "email": user.email,
            "branch": student.branch,
            "cgpa": student.cgpa,
            "year": student.year,
            "phone": student.phone,
            "resume": student.resume,
            "status": app.status,
            "interview_date": app.interview_date.strftime('%Y-%m-%d') if app.interview_date else None,
            "applied_at": app.applied_at.strftime('%Y-%m-%d %H:%M')
        })
    return jsonify(result), 200


# ---------- application status update ----------

@company_bp.route('/applications/<int:app_id>/status', methods=['PUT'])
@company_required
def update_application_status(app_id):
    company = get_current_company()
    if not company:
        return jsonify({"error": "Company profile not found"}), 404

    application = Application.query.get(app_id)
    if not application:
        return jsonify({"error": "Application not found"}), 404

    # make sure this application belongs to one of this company's drives
    drive = PlacementDrive.query.filter_by(id=application.drive_id, company_id=company.id).first()
    if not drive:
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    new_status = data.get('status', '').strip().lower()

    allowed = ['shortlisted', 'selected', 'rejected']
    if new_status not in allowed:
        return jsonify({
            "error": f"Invalid status transition. Allowed statuses are: {allowed}"
        }), 400

    application.status = new_status

    # allow setting interview_date when shortlisting
    if new_status == 'shortlisted' and data.get('interview_date'):
        try:
            interview_dt = datetime.strptime(data['interview_date'], '%Y-%m-%d')
            today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            if interview_dt < today_start:
                return jsonify({"error": "Interview date cannot be in the past"}), 400
            application.interview_date = interview_dt
        except ValueError:
            return jsonify({"error": "Invalid interview_date format. Use YYYY-MM-DD"}), 400

    db.session.commit()
    cache.delete(f'company_dashboard_{company.id}')
    cache.delete('admin_dashboard')
    cache.delete('student_drives') # To clear the already_applied cache if needed
    return jsonify({"message": f"Application status updated to '{new_status}'"}), 200
