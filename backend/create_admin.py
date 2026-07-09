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
