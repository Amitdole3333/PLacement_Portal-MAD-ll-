from backend.models import User, Student, Company
from backend.extensions import db, cache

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
        cache.delete('admin_dashboard')
        return {"message": "Company registered successfully. Pending approval."}, 201
    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500
