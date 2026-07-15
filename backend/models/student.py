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
    is_blacklisted = db.Column(db.Boolean, default=False)
    
    user = db.relationship('User', backref=db.backref('student_profile', uselist=False))
