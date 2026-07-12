from backend.extensions import db
from datetime import datetime

class Application(db.Model):
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied')
    interview_date = db.Column(db.DateTime, nullable=True)  # set by company when shortlisting
    
    student = db.relationship('Student', backref=db.backref('applications', lazy=True))
    drive = db.relationship('PlacementDrive', backref=db.backref('applications', lazy=True))
