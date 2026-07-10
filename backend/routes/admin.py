from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models import User, Student, Company, PlacementDrive, Application
from backend.extensions import db
from sqlalchemy import or_

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def admin_required(fn):
    @jwt_required()
    def wrapper(*args, **kwargs):
        current_user = get_jwt_identity()
        if current_user.get('role') != 'admin':
            return jsonify({"error": "Unauthorized access. Admin role required."}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard_stats():
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    pending_companies = Company.query.filter_by(approval_status='pending').count()
    pending_drives = PlacementDrive.query.filter_by(status='pending').count()
    total_applications = Application.query.count()
    
    return jsonify({
        "total_students": total_students,
        "total_companies": total_companies,
        "total_drives": total_drives,
        "pending_companies": pending_companies,
        "pending_drives": pending_drives,
        "total_applications": total_applications
    }), 200

# Company Approval
@admin_bp.route('/companies', methods=['GET'])
@admin_required
def get_companies():
    companies = Company.query.all()
    result = []
    for comp in companies:
        result.append({
            "id": comp.id,
            "company_name": comp.company_name,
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
    return jsonify({"message": "Company approved successfully"}), 200

@admin_bp.route('/company/<int:id>/reject', methods=['PUT'])
@admin_required
def reject_company(id):
    company = Company.query.get(id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.approval_status = 'rejected'
    db.session.commit()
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
    return jsonify({"message": "Company activated successfully"}), 200

# Placement Drive Approval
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
            "status": drive.status
        })
    return jsonify(result), 200

@admin_bp.route('/drive/<int:id>/approve', methods=['PUT'])
@admin_required
def approve_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = 'open'
    db.session.commit()
    return jsonify({"message": "Drive approved successfully"}), 200

@admin_bp.route('/drive/<int:id>/reject', methods=['PUT'])
@admin_required
def reject_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = 'rejected'
    db.session.commit()
    return jsonify({"message": "Drive rejected successfully"}), 200

@admin_bp.route('/drive/<int:id>/close', methods=['PUT'])
@admin_required
def close_drive(id):
    drive = PlacementDrive.query.get(id)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = 'closed'
    db.session.commit()
    return jsonify({"message": "Drive closed successfully"}), 200

# Student Management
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

# Search API
@admin_bp.route('/search', methods=['GET'])
@admin_required
def search():
    query = request.args.get('q', '')
    if not query:
        return jsonify({"error": "Search query is missing"}), 400
        
    search_term = f"%{query}%"
    
    # Search students by name or email
    students = Student.query.join(User).filter(
        or_(User.name.ilike(search_term), User.email.ilike(search_term))
    ).all()
    
    student_results = []
    for s in students:
         student_results.append({
             "id": s.id,
             "name": s.user.name,
             "email": s.user.email,
             "type": "student"
         })
         
    # Search companies by company name or email
    companies = Company.query.join(User).filter(
        or_(Company.company_name.ilike(search_term), User.email.ilike(search_term))
    ).all()
    
    company_results = []
    for c in companies:
        company_results.append({
            "id": c.id,
            "company_name": c.company_name,
            "email": c.user.email,
            "type": "company"
        })
        
    return jsonify({
        "students": student_results,
        "companies": company_results
    }), 200
