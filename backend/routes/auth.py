from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
import json
from backend.models import User
from backend.services.auth_service import register_student, register_company

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/register/student', methods=['POST'])
def register_student_route():
    data = request.get_json()
    required = ['name', 'email', 'password', 'branch', 'cgpa', 'year']
    if not all(k in data for k in required):
        return jsonify({"error": "Missing required fields"}), 400
    
    response, status = register_student(data)
    return jsonify(response), status

@auth_bp.route('/register/company', methods=['POST'])
def register_company_route():
    data = request.get_json()
    required = ['company_name', 'hr_name', 'email', 'password']
    if not all(k in data for k in required):
        return jsonify({"error": "Missing required fields"}), 400
    
    response, status = register_company(data)
    return jsonify(response), status

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    
    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        if not user.is_active:
             return jsonify({"error": "Account is inactive."}), 403
             
        if user.role == 'company':
            company = user.company_profile
            if company:
                status = company.approval_status.lower() if company.approval_status else 'pending'
                if status == 'pending':
                    return jsonify({"error": "Your company registration is pending admin approval."}), 403
                elif status == 'rejected':
                    return jsonify({"error": "Your company registration has been rejected. Please contact the Placement Cell."}), 403
                elif company.is_blacklisted:
                    return jsonify({"error": "Your account has been blacklisted by the Placement Cell. Please contact the administrator."}), 403
                    
        if user.role == 'student':
            student = user.student_profile
            if student and getattr(student, 'is_blacklisted', False):
                return jsonify({"error": "Your account has been blacklisted by the Placement Cell. Please contact the administrator."}), 403

        identity = json.dumps({'id': user.id, 'role': user.role, 'email': user.email})
        access_token = create_access_token(identity=identity)
        return jsonify({
            "access_token": access_token, 
            "user": {"id": user.id, "name": user.name, "role": user.role}
        }), 200
        
    return jsonify({"error": "Invalid credentials"}), 401
