from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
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
             
        access_token = create_access_token(identity={'id': user.id, 'role': user.role, 'email': user.email})
        return jsonify({
            "access_token": access_token, 
            "user": {"id": user.id, "name": user.name, "role": user.role}
        }), 200
        
    return jsonify({"error": "Invalid credentials"}), 401
