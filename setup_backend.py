import os

BASE_DIR = r"c:\Users\amitd\Downloads\Placement_portal(MAD-ll)"

def write_file(rel_path, content):
    path = os.path.join(BASE_DIR, rel_path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.strip() + '\n')

files = {
    'backend/requirements.txt': '''
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-JWT-Extended==4.5.3
Flask-CORS==4.0.0
python-dotenv==1.0.0
Werkzeug==3.0.1
''',
    'backend/.env.example': '''
SECRET_KEY=super-secret-key
JWT_SECRET_KEY=super-jwt-secret-key
DATABASE_URI=sqlite:///placement_portal.db
''',
    'backend/config.py': '''
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI', f"sqlite:///{os.path.join(BASE_DIR, 'placement_portal.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-dev-secret-key')
''',
    'backend/extensions.py': '''
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()
''',
    'backend/models/__init__.py': '''
from .user import User
from .student import Student
from .company import Company
from .placement_drive import PlacementDrive
from .application import Application
''',
    'backend/models/user.py': '''
from backend.extensions import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False) # admin, company, student
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password, password)
''',
    'backend/models/student.py': '''
from backend.extensions import db

class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    year = db.Column(db.Integer, nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    resume = db.Column(db.String(255), nullable=True)
    
    user = db.relationship('User', backref=db.backref('student_profile', uselist=False))
''',
    'backend/models/company.py': '''
from backend.extensions import db

class Company(db.Model):
    __tablename__ = 'companies'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    company_name = db.Column(db.String(100), nullable=False)
    website = db.Column(db.String(255), nullable=True)
    hr_name = db.Column(db.String(100), nullable=False)
    hr_email = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    approval_status = db.Column(db.String(20), default='pending')
    is_blacklisted = db.Column(db.Boolean, default=False)
    
    user = db.relationship('User', backref=db.backref('company_profile', uselist=False))
''',
    'backend/models/placement_drive.py': '''
from backend.extensions import db
from datetime import datetime

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drives'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    eligible_branch = db.Column(db.String(50), nullable=False)
    minimum_cgpa = db.Column(db.Float, default=0.0)
    eligible_year = db.Column(db.Integer, nullable=False)
    application_deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='open')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    company = db.relationship('Company', backref=db.backref('drives', lazy=True))
''',
    'backend/models/application.py': '''
from backend.extensions import db
from datetime import datetime

class Application(db.Model):
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied')
    
    student = db.relationship('Student', backref=db.backref('applications', lazy=True))
    drive = db.relationship('PlacementDrive', backref=db.backref('applications', lazy=True))
''',
    'backend/services/auth_service.py': '''
from backend.models import User, Student, Company
from backend.extensions import db

def register_student(data):
    if User.query.filter_by(email=data.get('email')).first():
        return {"error": "Email already registered"}, 400
        
    try:
        new_user = User(
            name=data.get('name'),
            email=data.get('email'),
            role='student'
        )
        new_user.set_password(data.get('password'))
        db.session.add(new_user)
        db.session.flush() # To get user.id before commit
        
        new_student = Student(
            user_id=new_user.id,
            branch=data.get('branch'),
            cgpa=data.get('cgpa'),
            year=data.get('year'),
            phone=data.get('phone', '')
        )
        db.session.add(new_student)
        db.session.commit()
        return {"message": "Student registered successfully"}, 201
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500

def register_company(data):
    if User.query.filter_by(email=data.get('email')).first():
        return {"error": "Email already registered"}, 400
        
    try:
        new_user = User(
            name=data.get('hr_name'),
            email=data.get('email'), # using company login email for user
            role='company'
        )
        new_user.set_password(data.get('password'))
        db.session.add(new_user)
        db.session.flush()
        
        new_company = Company(
            user_id=new_user.id,
            company_name=data.get('company_name'),
            website=data.get('website', ''),
            hr_name=data.get('hr_name'),
            hr_email=data.get('email')
        )
        db.session.add(new_company)
        db.session.commit()
        return {"message": "Company registered successfully. Pending approval."}, 201
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500
''',
    'backend/routes/auth.py': '''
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
''',
    'backend/utils/decorators.py': '''
from functools import wraps
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from flask import jsonify

def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            current_user = get_jwt_identity()
            if current_user.get('role') not in allowed_roles:
                return jsonify({"error": "Unauthorized access."}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
''',
    'backend/utils/validators.py': '''
import re

def is_valid_email(email):
    regex = r'^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'
    return bool(re.search(regex, email))

def is_valid_password(password):
    return len(password) >= 6
''',
    'backend/create_admin.py': '''
from backend.app import create_app
from backend.extensions import db
from backend.models import User

app = create_app()

def create_admin():
    with app.app_context():
        admin_email = "admin@placement.portal"
        if not User.query.filter_by(email=admin_email).first():
            admin = User(name="Admin", email=admin_email, role="admin")
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()
            print("Default admin created successfully.")
        else:
            print("Admin already exists.")

if __name__ == "__main__":
    create_admin()
''',
    'backend/app.py': '''
from flask import Flask
from backend.config import Config
from backend.extensions import db, jwt, cors
from backend.routes.auth import auth_bp
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app)

    app.register_blueprint(auth_bp)

    with app.app_context():
        db.create_all()

    @app.route('/')
    def index():
        return {"message": "Placement Portal API"}

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
''',
    'README.md': '''
# Placement Portal Application
Built with Flask and Vue 3.
''',
    '.gitignore': '''
venv/
__pycache__/
*.pyc
.env
instance/
backend/placement_portal.db
node_modules/
dist/
'''
}

for path, content in files.items():
    write_file(path, content)

# Create empty directories
for d in ['backend/templates', 'backend/static', 'backend/uploads/resumes']:
    write_file(os.path.join(d, '.gitkeep'), '')
